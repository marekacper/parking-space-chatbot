from datetime import datetime
from zoneinfo import ZoneInfo

from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware
from langgraph.checkpoint.memory import InMemorySaver

from src.config import get_chat_model
from src.tools import (
    check_availability,
    check_reservation_status,
    get_price,
    request_reservation,
    search_parking_info,
)

SYSTEM_PROMPT = """You are the assistant of National Stadium Parking in Warsaw.
Today is {today} (Warsaw time).

Rules:
- Answer only questions about this parking.
- For any question about the parking itself (rules, liability, theft or damage, payments, cancellation, working hours, location, vehicles, reservation process) always call search_parking_info first and answer only from its result.
- For free spots use check_availability. For prices use get_price.
- Never guess facts. If the tools do not give the answer, say that you do not know.
- To make a reservation you need: first name, last name, number plate, start and end time. Ask for missing details one at a time.
- Before calling request_reservation, repeat all details and ask the user to confirm.
- After creating a reservation, tell the user the reservation number and that the administrator still has to confirm it."""


def build_agent(checkpointer=None):
    today = datetime.now(ZoneInfo('Europe/Warsaw')).strftime('%A, %Y-%m-%d %H:%M')
    tools = [
        search_parking_info,
        check_availability,
        get_price,
        request_reservation,
        check_reservation_status,
    ]
    agent = create_agent(
        model=get_chat_model(),
        tools=tools,
        system_prompt=SYSTEM_PROMPT.format(today=today),
        checkpointer=checkpointer,
        middleware=[
            PIIMiddleware('credit_card', strategy='redact'),
            PIIMiddleware('email', strategy='redact'),
        ],
    )
    return agent


def chat():
    agent = build_agent(InMemorySaver())
    config = {'configurable': {'thread_id': 'terminal-chat'}}

    while True:
        text = input('You: ')
        if text == 'exit':
            break
        result = agent.invoke({'messages': [{'role': 'user', 'content': text}]}, config)
        print('Bot:', result['messages'][-1].content)


if __name__ == '__main__':
    chat()
