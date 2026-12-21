import asyncio
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from langchain_mcp_adapters.client import MultiServerMCPClient

from src.db import get_reservation
from src.validation import to_local_text

SERVER_CONFIG = {
    'reservations': {
        'transport': 'stdio',
        'command': sys.executable,
        'args': ['-m', 'src.mcp_server'],
    }
}


async def record_reservation(name, car_number, period, approved_at):
    client = MultiServerMCPClient(SERVER_CONFIG)
    tools = await client.get_tools()
    write_tool = next(tool for tool in tools if tool.name == 'write_reservation')
    return await write_tool.ainvoke(
        {
            'name': name,
            'car_number': car_number,
            'period': period,
            'approved_at': approved_at,
        }
    )


def record_approved(reservation_id):
    reservation = get_reservation(reservation_id)
    if reservation is None or reservation['status'] != 'confirmed':
        return False
    name = f'{reservation["first_name"]} {reservation["last_name"]}'
    start = to_local_text(reservation['start_at'])
    end = to_local_text(reservation['end_at'])
    approved_at = datetime.now(ZoneInfo('Europe/Warsaw')).strftime('%Y-%m-%d %H:%M')
    asyncio.run(
        record_reservation(
            name, reservation['plate_number'], f'{start} to {end}', approved_at
        )
    )
    return True
