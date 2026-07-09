import json
import urllib.parse

import requests

BASE_URL = "https://www.yamatan.net/api/trpc/hut.getWithRelation,hutEvent.getEvent"


def fetch_month_batch(hut_id, year, month, session=None):
    input_param = json.dumps({
        "0": {"json": {"hutId": hut_id}},
        "1": {"json": {"hutId": hut_id, "year": f"{year:04d}", "month": f"{month:02d}"}},
    })
    url = f"{BASE_URL}?batch=1&input={urllib.parse.quote(input_param)}"
    response = (session or requests).get(url, timeout=30)
    response.raise_for_status()
    batch = response.json()
    for item in batch:
        if "error" in item:
            raise RuntimeError(f"trpc error for {hut_id} {year}-{month:02d}: {item['error']}")
    return batch
