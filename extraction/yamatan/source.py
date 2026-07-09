from datetime import datetime, timezone

from extraction.schema import HutCalendar
from extraction.yamatan.availability import availability_for_month
from extraction.yamatan.fetch import fetch_month_batch

SITE = "yamatan"


def build_calendar(hut_id, month_batches):
    availability = {}
    for year, month, batch in month_batches:
        availability.update(availability_for_month(batch, year, month))
    return HutCalendar(site=SITE, hut_id=hut_id, fetched_at=datetime.now(timezone.utc), availability=availability)


def fetch_calendar(hut_id, year_months, session=None):
    month_batches = [(year, month, fetch_month_batch(hut_id, year, month, session)) for year, month in year_months]
    return build_calendar(hut_id, month_batches)
