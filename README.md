# Parking space chatbot

A chatbot that answers questions about a parking lot, takes reservation requests, and passes them to a human administrator for approval. Approved reservations are written to a text file through an MCP server. The parking lot and all its data (documents, names, plates) are fictional.

A short presentation with screenshots is located in docs/Parking_chatbot_presentation.pptx.


## Architecture

The whole flow is one LangGraph workflow with four nodes. A customer talks to a RAG agent; when the agent creates a reservation request, the graph stops and waits for the administrator. The decision decides what happens next.

```mermaid
flowchart TD
    start([start]) --> chat[chat: RAG agent]
    chat -->|reservation requested| admin_approval[admin_approval: wait for human]
    chat -->|no reservation| finish([end])
    admin_approval -->|confirmed| data_recording[data_recording: MCP server writes a line]
    admin_approval -->|rejected| rejected[rejected: customer is informed]
    data_recording --> finish
    rejected --> finish
```


Nodes:

- `chat` runs the customer-facing agent (LangChain, OpenAI model). It answers parking questions from documents and uses tools to check availability and prices, create a reservation request and check its status. After the agent answers, the node looks for a new reservation request in that turn only, so an old request is never approved twice.
- `admin_approval` calls `interrupt()`. The graph saves its state under a `thread_id` and returns the request data (name, plate, period in Warsaw time). The decision (`confirmed` or `rejected`) comes back through `Command(resume=...)` and is stored in the database.
- `data_recording` calls the MCP server, which appends one line to the reservations file.
- `rejected` only informs the customer. Nothing is written to the file.

Data is split by type. Static knowledge (eight markdown documents about the parking lot) lives in a Weaviate vector database. Dynamic data (reservations, statuses, prices per day) lives in SQLite. Personal data is never put into the vector database.

## Stages

The project was built in four stages. Each stage builds on the previous one, so a later tag contains the earlier stages as well. Tags `stage-1` to `stage-4` mark the state of the repository at the end of each stage.

**Stage 1, RAG chatbot.** A LangChain agent answers questions using retrieval from Weaviate (OpenAI `text-embedding-3-large` embeddings) and SQLite tools for availability, prices and reservations. Reservation details are collected in the conversation and validated (plate number, time period, overlaps, free spots). Credit card numbers and email addresses are redacted by a guardrail before they reach the model. Retrieval is evaluated with hit@1, Recall@5 and Precision@5 on two question sets (`src/evaluation.py`).

**Stage 2, human in the loop.** A second agent talks to the administrator in the console. It lists pending reservations and, only after the administrator confirms the tool call, sends the decision to a REST API (FastAPI). The customer chatbot creates requests with status `pending`; it can also tell the customer the status of a reservation when the customer gives the reservation number and the plate.

**Stage 3, MCP server.** After a reservation is confirmed, an MCP server writes one line to a text file in the format `Name | Car Number | Reservation Period | Approval Time`. The task allows a simple Python server; this one uses the official MCP Python SDK (`FastMCP`) over stdio, not FastAPI.

**Stage 4, LangGraph.** One graph connects the customer agent, the administrator approval and the recording (see Architecture). It is tested with a fake agent, and load-tested.

## Security

- The administrator API requires an `X-API-Key` header. The key is compared in constant time. If no key is configured on the server, every request is refused.
- A decision can be taken only once per reservation. The check is part of the SQL `UPDATE ... WHERE status = 'pending'`, so two administrators cannot confirm the same request.
- The MCP server runs over stdio. It is started as a subprocess and opens no network port.
- The customer agent has no access to the MCP tool. Only the application code calls it, and only after the administrator confirmed the reservation.
- The MCP server validates every field (not empty, at most 100 characters, no `|` or line breaks), takes the output file path from configuration instead of from a tool argument, and only appends to the file.
- Secrets (OpenAI key, proxy address, admin API key) are read from `.env`, which is not committed.

## Setup

Developed with Python 3.14. Docker is needed for Weaviate.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d
python -m src.ingest
```

Fill in `.env`:

- `OPENAI_API_KEY` (required). `OPENAI_BASE_URL` and `PROXY_SESSION_ID` are optional and only used when requests go through a proxy.
- `ADMIN_API_KEY` (required for the administrator API and agent). Generate one with `python -c "import secrets; print(secrets.token_urlsafe(32))"`.
- `ADMIN_API_URL` (optional, default `http://127.0.0.1:8000`) and `PARKING_DB` (optional, default `parking.db`).

## Running

The whole workflow from stage 4, customer and administrator in one terminal. When a reservation is requested, the script asks for the administrator decision (`c` to confirm, `r` to reject):

```bash
python -m src.graph
```

Approved reservations are appended to `approved_reservations.txt`.

The earlier stages can be run separately:

```bash
python -m src.agent                 # customer chatbot only
uvicorn src.admin_api:app           # administrator REST API
python -m src.admin_agent           # administrator agent (needs the API running)
```

## Tests

```bash
pytest
```

The tests use fakes instead of OpenAI, Weaviate and the MCP subprocess, so they run offline. They are run by GitHub Actions on every push.

Retrieval quality (`python -m src.evaluation`, top 5 chunks):

| Question set | hit@1 | hit@5 | Precision@5 | Median latency |
| --- | --- | --- | --- | --- |
| easy (14 questions) | 13/14 | 14/14 | 0.59 | 0.90 s |
| hard (16 questions) | 13/16 | 16/16 | 0.49 | 0.68 s |

Precision@5 cannot reach 1, because a question usually has fewer than five relevant chunks (the ceiling on the easy set is about 0.86).

## Load tests

`scripts/load_test.py` is run by hand because it calls real services. Start the API on a separate database and port, then run the script:

```bash
PARKING_DB=load_test.db uvicorn src.admin_api:app --port 8001
ADMIN_API_URL=http://127.0.0.1:8001 python -m scripts.load_test
```

Results from one run:

- Administrator confirmation: 20 parallel decisions on different reservations took 0.18 s, all accepted. 20 parallel decisions on one reservation gave exactly one `200` and nineteen `409`.
- MCP recording: 50 parallel writes produced 50 complete lines. The writes come from threads of one process, while the application starts a separate server process per approval; short appends are atomic on Unix, but this was not measured directly.
- Chatbot: one question took 3.9 s, five parallel questions took 4.4 s in total (median 3.5 s), no errors. An earlier run took 66 s with the OpenAI client retrying requests; it was not reproduced and is most likely a delay at the proxy.


## Known limitations

- The graph keeps its state in memory (`InMemorySaver`). If the script is stopped while it waits for the administrator, the reservation stays `pending` in the database, but the graph cannot be resumed. A real deployment would use a persistent checkpointer (SQLite or Postgres).
- In the stage 4 script the administrator decision is typed in the same terminal and written straight to the database. The REST API and the administrator agent from stage 2 are a separate channel and are not connected to the graph.
- Decisions are final: a confirmed or rejected reservation cannot be changed back.
- The administrator agent tools do not handle an unreachable API gracefully; the error is raised instead of being returned as text.
- The reservations file is written without a lock. Short single-line appends are safe on Unix, but this would need a lock or a database on another platform.