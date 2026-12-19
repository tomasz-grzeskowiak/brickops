from datetime import date

import pytest

from validate_extraction import date_from_phrase, validate

TUESDAY = date(2026, 12, 8)


@pytest.mark.parametrize("phrase, expected", [
    ("by next tue", date(2026, 12, 15)),
    ("by friday", date(2026, 12, 11)),
    ("by wed", date(2026, 12, 9)),
    ("by 18th", date(2026, 12, 18)),
    ("by 8 jan", date(2027, 1, 8)),
    ("due tomorrow 9 dec", date(2026, 12, 9)),
    ("today", TUESDAY),
    ("end of next week", date(2026, 12, 18)),
    ("before christmas??", None),
    ("from the last 2 weeks", None),
    ("monthly", None),
])
def test_date_from_phrase(phrase, expected):
    assert date_from_phrase(phrase, TUESDAY) == expected


def draft(**action):
    base = {"title": "Send the list", "owner": "Liam Ricci", "due_date": "2026-12-11", "date_source": "by friday", "confidence": "high"}
    return {"meeting": {"project_id": "PRJ-001", "date": "2026-12-08", "attendees": ["Liam Ricci"]}, "actions": [{**base, **action}]}


def test_correct_action_has_no_findings():
    assert validate(draft(), "liam sends the list by Friday.") == ([], [], [])


def test_wrong_weekday_blocks():
    errors, _, _ = validate(draft(due_date="2026-12-15"))
    assert "which is 2026-12-11" in errors[0]


def test_before_allows_an_earlier_day():
    assert validate(draft(date_source="before the 18th", due_date="2026-12-17"))[0] == []


def test_phrase_that_is_not_in_the_notes():
    _, warnings, _ = validate(draft(), "liam sends the list")
    assert "is not in the notes" in warnings[0]


def test_existing_change_request_is_linked():
    proposal = {**draft(), "change_requests": [{"id": None, "title": "Feeder redesign", "type": "Budget Change"}]}
    proposal["meeting"]["project_id"] = "PRJ-006"
    assert "CR-005" in validate(proposal)[2][0]
