import csv
import itertools
import sys
import time
from datetime import date, datetime
from pathlib import Path

import requests
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent))
from alerts.notify import send_ntfy
from extraction.yamatan.source import fetch_calendar

SPAM_THRESHOLD = 5


def month_range(start, end):
    months = []
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        months.append((year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


def diff_events(hut, category_totals, state):
    events = []
    for stay_date, totals in sorted(category_totals.items()):
        for category, new in totals.items():
            key = (hut, stay_date, category)
            old = state.get(key)
            state[key] = new
            if old is None or old == new or (old >= SPAM_THRESHOLD and new >= SPAM_THRESHOLD):
                continue
            events.append([datetime.now().isoformat(timespec="seconds"), stay_date.isoformat(), hut, category, old, new])
    return events


def filter_alert_events(events, alert_min_date, alert_max_date):
    hits = []
    for event in events:
        _, stay_date, hut, category, old, new = event
        if not alert_min_date <= date.fromisoformat(stay_date) <= alert_max_date:
            continue
        if (category == "private" and old == 0 and new >= 1) or (category == "dorm" and old <= 1 and new >= 2):
            hits.append(event)
    return hits


def send_alerts(topic, hits):
    for _, stay_date, hut, category, old, new in hits:
        url = f"https://www.yamatan.net/en/hut/{hut}/plan?year={stay_date[:4]}&month={stay_date[5:7]}"
        try:
            send_ntfy(topic, title=f"{hut} {stay_date}", message=f"{category}: {old} -> {new}\n{url}")
        except requests.RequestException as e:
            print(f"{datetime.now().isoformat(timespec='seconds')} alert failed: {e}", flush=True)


def append_events(path, events):
    write_header = not path.exists()
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["registered_at", "stay_date", "hut", "category", "old_available", "new_available"])
        writer.writerows(events)


def main(config_path):
    config = yaml.safe_load(Path(config_path).read_text())
    min_date, max_date = config["min_date"], config["max_date"]
    alert_config = config["alerts"]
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
        totals = {d: t for d, t in calendar.category_totals().items() if min_date <= d <= max_date}
        events = diff_events(hut, totals, state)
        if events:
            append_events(events_path, events)
        hits = filter_alert_events(events, alert_config["min_date"], alert_config["max_date"])
        if hits:
            send_alerts(alert_config["ntfy_topic"], hits)
        open_days = sum(1 for t in totals.values() if any(n > 0 for n in t.values()))
        print(f"{datetime.now().isoformat(timespec='seconds')} {hut}: {len(totals)} dates, {open_days} with availability, {len(events)} events, {len(hits)} alerts", flush=True)
        time.sleep(config["cycle_seconds"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "scripts/scraper/yamatan.yaml")
