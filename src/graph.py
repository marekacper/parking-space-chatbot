import re
from functools import lru_cache
from typing import Annotated

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command, interrupt
from typing_extensions import TypedDict

from src.agent import build_agent
from src.db import get_reservation, update_reservation_status
from src.recorder import record_approved
from src.validation import to_local_text


class ReservationState(TypedDict):
    messages: Annotated[list, add_messages]
    reservation_id: str | None
    decision: str | None


@lru_cache
def get_chat_agent():
    return build_agent()


def find_reservation_id(messages):
    new_messages = []
    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            break
        new_messages.append(message)

    for message in new_messages:
        if isinstance(message, ToolMessage) and message.name == 'request_reservation':
            match = re.search(r'number ([0-9a-f-]{36})', message.content)
            if match:
                return match.group(1)
    return None


def chat_node(state):
    agent = get_chat_agent()
    result = agent.invoke({'messages': state['messages']})
    new_messages = result['messages'][len(state['messages']) :]
    return {
        'messages': new_messages,
        'reservation_id': find_reservation_id(result['messages']),
        'decision': None,
    }


def admin_approval_node(state):
    reservation = get_reservation(state['reservation_id'])
    decision = interrupt(
        {
            'reservation_id': state['reservation_id'],
            'name': f'{reservation["first_name"]} {reservation["last_name"]}',
            'plate': reservation['plate_number'],
            'start': to_local_text(reservation['start_at']),
            'end': to_local_text(reservation['end_at']),
        }
    )
    update_reservation_status(state['reservation_id'], decision)
    return {'decision': decision}


def data_recording_node(state):
    try:
        recorded = record_approved(state['reservation_id'])
    except Exception:
        recorded = False

    if recorded:
        text = 'Your reservation was confirmed by the administrator.'
    else:
        text = 'Your reservation was confirmed, but saving it to the file failed'
    return {'messages': [AIMessage(content=text)]}


def rejected_node(state):
    text = 'Your reservation was rejected by the administrator'
    return {'messages': [AIMessage(content=text)]}


def after_chat(state):
    if state['reservation_id']:
        return 'admin_approval'
    return END


def after_approval(state):
    if state['decision'] == 'confirmed':
        return 'data_recording'
    return 'rejected'


def build_graph(checkpointer):
    builder = StateGraph(ReservationState)
    builder.add_node('chat', chat_node)
    builder.add_node('admin_approval', admin_approval_node)
    builder.add_node('data_recording', data_recording_node)
    builder.add_node('rejected', rejected_node)

    builder.add_edge(START, 'chat')
    builder.add_conditional_edges(
        'chat', after_chat, {'admin_approval': 'admin_approval', END: END}
    )
    builder.add_conditional_edges(
        'admin_approval',
        after_approval,
        {'data_recording': 'data_recording', 'rejected': 'rejected'},
    )
    builder.add_edge('data_recording', END)
    builder.add_edge('rejected', END)
    return builder.compile(checkpointer=checkpointer)


def ask_admin(request):
    print(
        f'[ADMIN] {request["name"]}, {request["plate"]}, '
        f'{request["start"]} - {request["end"]}'
    )
    while True:
        answer = input('[ADMIN] confirm or reject (c/r): ').strip().lower()
        if answer == 'c':
            return 'confirmed'
        if answer == 'r':
            return 'rejected'


def main():
    app = build_graph(InMemorySaver())
    config = {'configurable': {'thread_id': 'customer-1'}}
    print('Parking chatbot. Type exit to quit.')

    while True:
        text = input('You: ')
        if text.strip().lower() == 'exit':
            break

        result = app.invoke({'messages': [HumanMessage(content=text)]}, config)
        print('Bot:', result['messages'][-1].content)

        while '__interrupt__' in result:
            request = result['__interrupt__'][0].value
            decision = ask_admin(request)
            result = app.invoke(Command(resume=decision), config)
            print('Bot:', result['messages'][-1].content)


if __name__ == '__main__':
    main()
