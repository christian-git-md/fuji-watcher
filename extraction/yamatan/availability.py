import calendar

from extraction.yamatan.calendar_formula import blocked_dates, remaining


def parse_batch(batch):
    return batch[0]["result"]["data"]["json"], batch[1]["result"]["data"]["json"]["reservations"]


def room_is_open(room, date):
    start = room["public_start_date"]
    end = room["public_end_date"]
    if not room["publish"]:
        return False
    if start and date < start[:10]:
        return False
    if end and date > end[:10]:
        return False
    return True


def availability_for_month(batch, year, month):
    """Returns {date: {room_name: bookable_count}} for the given month.
    Only valid for the month the hutEvent.getEvent request was made for --
    the API returns reservations for a window around that month only."""
    hut, reservations = parse_batch(batch)
    days_in_month = calendar.monthrange(year, month)[1]
    result = {}
    for day in range(1, days_in_month + 1):
        date = f"{year:04d}-{month:02d}-{day:02d}"
        rooms = {}
        for room in hut["rooms"]:
            if not room_is_open(room, date):
                continue
            if date in blocked_dates(room):
                rooms[room["name"]] = 0
            else:
                rooms[room["name"]] = max(remaining(hut, reservations, room, date), 0)
        if rooms:
            result[date] = rooms
    return result
