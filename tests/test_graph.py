from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import src.graph as graph

RESERVATION_ID = '11111111-2222-3333-4444-555555555555'
RESERVATION = {
    'first_name': 'Jan',
    'last_name': 'Test',
    'plate_number': 'WX12345',
    'start_at': '2027-01-10T09:00:00+00:00',
    'end_at': '2027-01-10T11:00:00+00:00',
}


class FakeAgent:
    def __init__(self, creates_reservation):
        self.creates_reservation = creates_reservation

    def invoke(self, data):
        reply = [AIMessage(content='Hello!')]
        if self.creates_reservation:
            text = f'Reservation request created, number {RESERVATION_ID}.'
            tool_message = ToolMessage(
                content=text, name='request_reservation', tool_call_id='1'
            )
            reply = [tool_message, AIMessage(content='Request sent.')]
        return {'messages': data['messages'] + reply}


def make_graph(monkeypatch, creates_reservation=True):
    saved = []
    recorded = []

    def fake_update(reservation_id, status):
        saved.append(status)
        return True

    def fake_record(reservation_id):
        recorded.append(reservation_id)
        return True

    monkeypatch.setattr(graph, 'get_chat_agent', lambda: FakeAgent(creates_reservation))
    monkeypatch.setattr(graph, 'get_reservation', lambda reservation_id: RESERVATION)
    monkeypatch.setattr(graph, 'update_reservation_status', fake_update)
    monkeypatch.setattr(graph, 'record_approved', fake_record)
    return graph.build_graph(InMemorySaver()), saved, recorded


def test_confirmed_reservation_is_recorded(monkeypatch):
    app, saved, recorded = make_graph(monkeypatch)
    config = {'configurable': {'thread_id': 't1'}}

    result = app.invoke({'messages': [HumanMessage(content='Book a space')]}, config)
    assert result['__interrupt__'][0].value['plate'] == 'WX12345'

    result = app.invoke(Command(resume='confirmed'), config)
    assert saved == ['confirmed']
    assert recorded == [RESERVATION_ID]
    assert 'confirmed' in result['messages'][-1].content


def test_rejected_reservation_is_not_recorded(monkeypatch):
    app, saved, recorded = make_graph(monkeypatch)
    config = {'configurable': {'thread_id': 't2'}}

    app.invoke({'messages': [HumanMessage(content='Book a space')]}, config)
    result = app.invoke(Command(resume='rejected'), config)

    assert saved == ['rejected']
    assert recorded == []
    assert 'rejected' in result['messages'][-1].content


def test_normal_chat_does_not_ask_admin(monkeypatch):
    app, saved, recorded = make_graph(monkeypatch, creates_reservation=False)
    config = {'configurable': {'thread_id': 't3'}}

    result = app.invoke({'messages': [HumanMessage(content='Hi')]}, config)

    assert '__interrupt__' not in result
    assert saved == []
    assert recorded == []
