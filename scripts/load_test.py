import logging
import os
import random
import statistics
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

import src.mcp_server as mcp_server
from src.agent import build_agent
from src.db import init_db
from src.reservations import create_reservation

load_dotenv()
logging.getLogger('httpx').setLevel(logging.WARNING)

DB = 'load_test.db'
API_URL = os.getenv('ADMIN_API_URL', 'http://127.0.0.1:8000')
HEADERS = {'X-API-Key': os.getenv('ADMIN_API_KEY', '')}
START = '2027-01-15T10:00:00+00:00'
END = '2027-01-15T12:00:00+00:00'


def create_test_reservations(count):
    init_db(DB)
    plates = random.sample(range(100000), count)
    return [
        create_reservation('Load', 'Test', f'WX{number:05d}', START, END, DB)
        for number in plates
    ]


def decide(reservation_id, status):
    response = httpx.post(
        f'{API_URL}/reservations/{reservation_id}/decision',
        json={'status': status},
        headers=HEADERS,
    )
    return response.status_code


def run_parallel(function, arguments):
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=len(arguments)) as pool:
        results = list(pool.map(function, arguments))
    return results, time.perf_counter() - started


def load_admin_api(count=20):
    ids = create_test_reservations(count)
    results, seconds = run_parallel(lambda r: decide(r, 'rejected'), ids)
    print(
        f'{count} different reservations: {seconds:.2f}s, codes {sorted(set(results))}'
    )

    same = create_test_reservations(1)[0]
    results, seconds = run_parallel(lambda _: decide(same, 'rejected'), range(count))
    print(
        f'one reservation: {seconds:.2f}s, 200 x {results.count(200)}, 409 x {results.count(409)}'
    )


def load_mcp_recording(count=50):
    path = Path(tempfile.mkdtemp()) / 'load_reservations.txt'
    mcp_server.RESERVATIONS_FILE = path

    def write(number):
        return mcp_server.write_reservation(
            f'Load {number}',
            f'WX{number:05d}',
            '2027-01-15 10:00 to 2027-01-15 12:00',
            '2026-12-21 14:40',
        )

    results, seconds = run_parallel(write, range(count))
    lines = path.read_text().splitlines()
    complete = [line for line in lines if line.count(' | ') == 3]
    print(
        f'{count} writes: {seconds:.2f}s, lines {len(lines)}, complete {len(complete)}'
    )


QUESTIONS = [
    'Where is the parking located?',
    'What are the opening hours?',
    'Is there electric car charging?',
    'How can I pay for parking?',
    'What is the maximum vehicle height?',
]


def load_chatbot():
    agent = build_agent()

    def ask(question):
        started = time.perf_counter()
        try:
            agent.invoke({'messages': [HumanMessage(content=question)]})
            return time.perf_counter() - started, None
        except Exception as error:
            return time.perf_counter() - started, repr(error)

    single_seconds, single_error = ask(QUESTIONS[0])
    print(f'single question: {single_seconds:.2f}s, error {single_error}')
    results, seconds = run_parallel(ask, QUESTIONS)
    times = [t for t, error in results if error is None]
    errors = [error for t, error in results if error is not None]
    print(f'{len(QUESTIONS)} questions: {seconds:.2f}s total, errors {len(errors)}')
    if times:
        print(f'median {statistics.median(times):.2f}s, max {max(times):.2f}s')
    if errors:
        print('first error:', errors[0])


if __name__ == '__main__':
    load_admin_api()
    load_mcp_recording()
    load_chatbot()
