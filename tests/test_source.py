import json
from datetime import date
from pathlib import Path

from extraction.yamatan.source import build_calendar

BATCHES = json.loads((Path(__file__).parent / "fixtures" / "trpc_batches.json").read_text())


def test_build_calendar():
    calendar = build_calendar("ikedakan", [(2026, 7, BATCHES[0]), (2026, 8, BATCHES[1]), (2026, 9, BATCHES[2])])
    assert calendar.site == "yamatan"
    assert calendar.hut_id == "ikedakan"
    assert min(calendar.availability) == date(2026, 7, 10)
    assert max(calendar.availability) == date(2026, 9, 9)
    totals = calendar.totals()
    assert totals[date(2026, 7, 16)] == 8
    assert totals[date(2026, 8, 1)] == 7
    assert totals[date(2026, 8, 14)] == 1
    assert totals[date(2026, 9, 5)] == 0
