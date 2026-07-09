import csv
import itertools
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent))
from extraction.yamatan.source import fetch_calendar

SPAM_THRESHOLD = 5


def month_range(start, end):
    months = []
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        months.append((year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


def diff_events(hut, totals, state):
    events = []
    for stay_date, new in sorted(totals.items()):
        old = state.get((hut, stay_date))
        state[(hut, stay_date)] = new
        if old is None or old == new or (old >= SPAM_THRESHOLD and new >= SPAM_THRESHOLD):
            continue
        events.append([datetime.now().isoformat(timespec="seconds"), stay_date.isoformat(), hut, old, new])
    return events


def append_events(path, events):
    write_header = not path.exists()
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["registered_at", "stay_date", "hut", "old_available", "new_available"])
        writer.writerows(events)


def main(config_path):
    config = yaml.safe_load(Path(config_path).read_text())
    min_date, max_date = config["min_date"], config["max_date"]
    months = month_range(min_date, max_date)
    events_path = Path(config["events_file"])
    session = requests.Session()
    state = {}
    for hut in itertools.cycle(config["huts"]):
        try:
            calendar = fetch_calendar(hut, months, session)
        except requests.RequestException as e:
            print(f"{datetime.now().isoformat(timespec='seconds')} {hut}: fetch failed: {e}", flush=True)
            time.sleep(config["cycle_seconds"])
            continue
        totals = {d: n for d, n in calendar.totals().items() if min_date <= d <= max_date}
        events = diff_events(hut, totals, state)
        if events:
            append_events(events_path, events)
        open_days = sum(1 for n in totals.values() if n > 0)
        print(f"{datetime.now().isoformat(timespec='seconds')} {hut}: {len(totals)} dates, {open_days} with availability, {len(events)} events", flush=True)
        time.sleep(config["cycle_seconds"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "scripts/scraper/yamatan.yaml")
