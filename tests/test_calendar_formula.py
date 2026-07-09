import json
from pathlib import Path

import pytest

from extraction.yamatan.calendar_formula import cell_symbol

FIXTURES = Path(__file__).parent / "fixtures"
BATCHES = json.loads((FIXTURES / "trpc_batches.json").read_text())
RENDERED = json.loads((FIXTURES / "rendered_calendars.json").read_text())
MONTHS = ["07", "08", "09"]


def cell_cases():
    cases = []
    for batch_index, month in enumerate(MONTHS):
        for tab in ("shared", "private"):
            for date, cells in RENDERED[month][tab].items():
                for cell in cells:
                    symbol, room_name = cell.split("/")
                    cases.append(pytest.param(batch_index, room_name, date, symbol, id=f"{date}-{room_name}"))
    return cases


@pytest.mark.parametrize("batch_index,room_name,date,expected", cell_cases())
def test_cell_symbol_matches_rendered_calendar(batch_index, room_name, date, expected):
    hut = BATCHES[batch_index][0]["result"]["data"]["json"]
    reservations = BATCHES[batch_index][1]["result"]["data"]["json"]["reservations"]
    room = next(r for r in hut["rooms"] if r["name"] == room_name)
    assert cell_symbol(hut, reservations, room, date) == expected
