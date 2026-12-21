from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from src.admin_tools import decide_reservation, list_pending_reservations
from src.config import get_chat_model

SYSTEM_PROMPT = """You are an assistant for the parking administrator.
You help the administrator review reservation requests and record decisions.
Use list_pending_reservations to show reservations waiting for a decision.
Use decide_reservation only when the administrator clearly asks to confirm or reject a specific reservation. Never decide on your own.
Use the reservation number exactly as returned by list_pending_reservations.
Answer in the language of the administrator, briefly."""


def build_admin_agent():
    return create_agent(
        model=get_chat_model(),
        tools=[list_pending_reservations, decide_reservation],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=InMemorySaver(),
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={
                    'list_pending_reservations': False,
                    'decide_reservation': {'allowed_decisions': ['approve', 'reject']},
                }
            )
        ],
    )


def chat():
    agent = build_admin_agent()
    config = {'configurable': {'thread_id': 'admin-chat'}}
    print('Admin assistant. Type exit to quit.')
    while True:
        text = input('Admin: ')
        if text.strip().lower() == 'exit':
            break
        result = agent.invoke({'messages': [{'role': 'user', 'content': text}]}, config)
        while '__interrupt__' in result:
            request = result['__interrupt__'][0].value['action_requests'][0]
            print(f'Agent wants to call {request["name"]} with {request["args"]}')
            answer = input('Approve? (y/n): ')
            if answer.strip().lower() == 'y':
                decision = {'type': 'approve'}
            else:
                decision = {
                    'type': 'reject',
                    'message': 'The administrator rejected this action.',
                }
            result = agent.invoke(Command(resume={'decisions': [decision]}), config)
        print('Bot:', result['messages'][-1].content)


if __name__ == '__main__':
    chat()
