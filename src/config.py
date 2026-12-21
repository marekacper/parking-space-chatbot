import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

load_dotenv()

CHAT_MODEL = 'gpt-4o-mini'
EMBEDDING_MODEL = 'text-embedding-3-large'


def proxy_headers():
    session_id = os.getenv('PROXY_SESSION_ID')
    return {'x-session-id': session_id} if session_id else None


def get_chat_model():
    return ChatOpenAI(model=CHAT_MODEL, default_headers=proxy_headers())


def get_embeddings():
    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        default_headers=proxy_headers(),
        check_embedding_ctx_length=False,
    )
