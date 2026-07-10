import json
from pathlib import Path

from extraction.yamatan.availability import availability_for_month

BATCHES = json.loads((Path(__file__).parent / "fixtures" / "trpc_batches.json").read_text())


def as_counts(rooms):
    return {r["room"]: r["available"] for r in rooms}


def test_july():
    table = availability_for_month(BATCHES[0], 2026, 7)
    assert "2026-07-09" not in table
    assert as_counts(table["2026-07-11"]) == {"大部屋": 5, "2人部屋": 0, "3人部屋": 0}
    assert as_counts(table["2026-07-13"]) == {"大部屋": 6, "2人部屋": 1, "3人部屋": 1}
    assert as_counts(table["2026-07-16"]) == {"大部屋": 2, "2人部屋": 3, "3人部屋": 3}
    assert as_counts(table["2026-07-17"]) == {"大部屋": 0, "2人部屋": 0, "3人部屋": 0}


def test_august():
    table = availability_for_month(BATCHES[1], 2026, 8)
    assert len(table) == 31
    assert table["2026-08-01"] == [
        {"room": "大部屋", "category": "dorm", "available": 0},
        {"room": "2人部屋", "category": "private", "available": 7},
        {"room": "3人部屋", "category": "private", "available": 0},
    ]
    assert as_counts(table["2026-08-14"])["大部屋"] == 1
    assert as_counts(table["2026-08-18"])["2人部屋"] == 1


def test_september_fully_booked():
    table = availability_for_month(BATCHES[2], 2026, 9)
    assert sorted(table) == [f"2026-09-0{d}" for d in range(1, 10)]
    assert all(r["available"] == 0 for rooms in table.values() for r in rooms)
