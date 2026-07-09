"""Reimplementation of yamatan.net's client-side availability calculation
(genericCalculateCalenderEvent in the site's JS bundle). Verified cell-by-cell
against the rendered calendar; see tests/test_calendar_formula.py."""


def is_private(room):
    return len(room["private_rooms"]) > 0


def blocked_dates(room):
    controls = [c["DateRsvAvailabilityControl"] for c in room["DateRsvAvailabilityControlToRoom"]]
    return {c["date"] for c in controls if c["prohibitNewRsvForUser"]}


def adjustment_sum(adjustments, room_id, date):
    return sum(
        a["adjustment_num"]
        for a in adjustments
        if a["room_id"] == room_id and a["start_date"][:10] <= date <= a["end_date"][:10]
    )


def remaining(hut, reservations, room, date):
    if is_private(room):
        booked = sum(
            1
            for r in reservations
            if r["room_id"] == room["id"] and r["private_room_id"] and r["start_date"] <= date < r["end_date"]
        )
        return (room["total"] or 1) + adjustment_sum(hut["roomAdjustments"], room["id"], date) - booked
    booked = sum(
        r["total_guest_num"]
        for r in reservations
        if r["room_id"] == room["id"] and r["start_date"] <= date < r["end_date"]
    )
    return room["capacity"] + adjustment_sum(hut["adjustments"], room["id"], date) - booked


def cell_symbol(hut, reservations, room, date):
    k = remaining(hut, reservations, room, date)
    if date in blocked_dates(room):
        return "×"
    if is_private(room):
        if k <= 0:
            return "×"
        return f"残{k}室" if hut["privateRoomStockNumDisplay"] else "○"
    if k <= 0:
        return "×"
    return f"残{k}名" if k / room["capacity"] <= 0.2 else "○"
