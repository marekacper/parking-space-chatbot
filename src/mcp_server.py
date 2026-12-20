import os 
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("parking-reservations")
RESERVATIONS_FILE = Path(os.getenv("RESERVATIONS_FILE", "approved_reservations.txt"))

def check_field(name, value):
    if not value or not value.strip():
        raise ValueError(f"{name} is empty")
    if len(value) > 100:
        raise ValueError(f"{name} is too long")
    if "|" in value or "\n" in value or "\r" in value:
        raise ValueError(f"{name} contains forbidden characters")
        
@mcp.tool()
def write_reservation(name: str, car_number: str, period: str, approved_at: str) -> str:
    """Append an approved parking reservation to the reservation file."""
    check_field("name", name)
    check_field("car_number", car_number)
    check_field("period", period)
    check_field("approved_at", approved_at)
    line = f"{name} | {car_number} | {period} | {approved_at}\n"
    with RESERVATIONS_FILE.open("a", encoding="utf-8") as file:
        file.write(line)
    return f"Saved: {line.strip()}"


if __name__ == "__main__":
    mcp.run(transport="stdio")