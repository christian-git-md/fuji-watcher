from datetime import date

from scripts.watch_yamatan import diff_events, filter_alert_events

D = date(2026, 8, 14)
ALERT_MIN, ALERT_MAX = date(2026, 8, 18), date(2026, 8, 19)


def event(stay_date, category, old, new):
    return ["2026-07-10T12:00:00", stay_date, "ikedakan", category, old, new]


def test_alert_on_private_becoming_available():
    assert filter_alert_events([event("2026-08-18", "private", 0, 1)], ALERT_MIN, ALERT_MAX) != []
    assert filter_alert_events([event("2026-08-18", "private", 1, 2)], ALERT_MIN, ALERT_MAX) == []
    assert filter_alert_events([event("2026-08-18", "private", 1, 0)], ALERT_MIN, ALERT_MAX) == []


def test_alert_on_dorm_reaching_two():
    assert filter_alert_events([event("2026-08-19", "dorm", 0, 2)], ALERT_MIN, ALERT_MAX) != []
    assert filter_alert_events([event("2026-08-19", "dorm", 1, 3)], ALERT_MIN, ALERT_MAX) != []
    assert filter_alert_events([event("2026-08-19", "dorm", 0, 1)], ALERT_MIN, ALERT_MAX) == []
    assert filter_alert_events([event("2026-08-19", "dorm", 2, 4)], ALERT_MIN, ALERT_MAX) == []


def test_alert_only_within_date_window():
    assert filter_alert_events([event("2026-08-17", "private", 0, 1)], ALERT_MIN, ALERT_MAX) == []
    assert filter_alert_events([event("2026-08-20", "dorm", 0, 5)], ALERT_MIN, ALERT_MAX) == []


def test_first_observation_is_baseline_not_event():
    state = {}
    assert diff_events("ikedakan", {D: {"dorm": 3, "private": 1}}, state) == []
    assert state == {("ikedakan", D, "dorm"): 3, ("ikedakan", D, "private"): 1}


def test_change_creates_event_with_category():
    state = {("ikedakan", D, "dorm"): 0, ("ikedakan", D, "private"): 1}
    events = diff_events("ikedakan", {D: {"dorm": 2, "private": 1}}, state)
    assert len(events) == 1
    assert events[0][1:] == ["2026-08-14", "ikedakan", "dorm", 0, 2]
    assert state[("ikedakan", D, "dorm")] == 2


def test_categories_tracked_independently():
    state = {("ikedakan", D, "dorm"): 0, ("ikedakan", D, "private"): 0}
    events = diff_events("ikedakan", {D: {"dorm": 1, "private": 2}}, state)
    assert [e[3:] for e in events] == [["dorm", 0, 1], ["private", 0, 2]]


def test_no_event_without_change():
    state = {("ikedakan", D, "dorm"): 2, ("ikedakan", D, "private"): 0}
    assert diff_events("ikedakan", {D: {"dorm": 2, "private": 0}}, state) == []


def test_spam_suppressed_when_both_at_least_five():
    state = {("ikedakan", D, "dorm"): 7, ("ikedakan", D, "private"): 0}
    assert diff_events("ikedakan", {D: {"dorm": 9, "private": 0}}, state) == []
    assert state[("ikedakan", D, "dorm")] == 9
    assert diff_events("ikedakan", {D: {"dorm": 4, "private": 0}}, state) != []
