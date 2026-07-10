import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from alerts.notify import send_ntfy

TOPIC = "fuji-watcher-x8k2p9"

send_ntfy(
    TOPIC,
    title="ikedakan 2026-08-14",
    message="dorm: 0 -> 2 spots available\nhttps://www.yamatan.net/en/hut/ikedakan/plan?year=2026&month=08",
)
print(f"sent to https://ntfy.sh/{TOPIC}")
