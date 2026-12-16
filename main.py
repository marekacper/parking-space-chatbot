from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

model = ChatOpenAI(
    model='gpt-4o-mini',
    default_headers={'x-session-id': 'parking-chatbot-dev'}
)
question = 'Who is Einstein'
answer = model.invoke(question)

print(answer.content)