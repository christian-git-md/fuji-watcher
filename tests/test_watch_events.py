from datetime import date

from scripts.watch_yamatan import diff_events

D = date(2026, 8, 14)


def test_first_observation_is_baseline_not_event():
    state = {}
    assert diff_events("ikedakan", {D: 3}, state) == []
    assert state == {("ikedakan", D): 3}


def test_change_creates_event():
    state = {("ikedakan", D): 0}
    events = diff_events("ikedakan", {D: 2}, state)
    assert len(events) == 1
    assert events[0][1:] == ["2026-08-14", "ikedakan", 0, 2]
    assert state[("ikedakan", D)] == 2


def test_no_event_without_change():
    state = {("ikedakan", D): 2}
    assert diff_events("ikedakan", {D: 2}, state) == []


def test_spam_suppressed_when_both_at_least_five():
    state = {("ikedakan", D): 7}
    assert diff_events("ikedakan", {D: 9}, state) == []
    assert state[("ikedakan", D)] == 9
    assert diff_events("ikedakan", {D: 4}, state) != []
