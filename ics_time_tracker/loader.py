"""
Load a .ics file and expand recurring events within a date range.

This is a thin, well-tested wrapper around `icalendar` (parsing) and
`recurring_ical_events` (expanding RRULEs into concrete occurrences) so the
rest of the codebase can just deal with plain event objects.
"""

from datetime import date, datetime
from pathlib import Path
from typing import List, Union

import icalendar
import recurring_ical_events


def load_events(ics_path: Union[str, Path], start: date, end: date) -> List["icalendar.Event"]:
    """
    Parse the .ics file at `ics_path` and return every event occurrence
    (including expanded recurring events) whose start falls in [start, end].

    `end` is inclusive at the day level -- e.g. end=date(2026,4,26) includes
    events that start on April 26th.
    """
    ics_path = Path(ics_path)
    with ics_path.open("rb") as f:
        calendar = icalendar.Calendar.from_ical(f.read())

    # recurring_ical_events treats `end` as exclusive, so bump it by one day
    # to make the caller's range feel inclusive, which is the more intuitive
    # behavior for "give me everything through April 26th".
    from datetime import timedelta

    return recurring_ical_events.of(calendar).between(start, end + timedelta(days=1))


def event_hours(event: "icalendar.Event") -> float:
    """
    Duration of an event in hours. All-day events (where DTSTART/DTEND are
    `date` objects rather than `datetime`) return 0.0, since they don't
    represent a meaningful block of time spent -- they're typically deadline
    markers, not actual events you attended.
    """
    dtstart = event.get("DTSTART").dt
    dtend_field = event.get("DTEND")
    dtend = dtend_field.dt if dtend_field else None

    if dtend is None:
        return 0.0

    if isinstance(dtstart, datetime) and isinstance(dtend, datetime):
        return (dtend - dtstart).total_seconds() / 3600

    return 0.0


def event_date(event: "icalendar.Event") -> date:
    """The calendar date (not datetime) an event starts on."""
    dtstart = event.get("DTSTART").dt
    return dtstart.date() if isinstance(dtstart, datetime) else dtstart


def event_summary(event: "icalendar.Event") -> str:
    """The event's SUMMARY (title), or an empty string if it has none."""
    return str(event.get("SUMMARY", ""))
