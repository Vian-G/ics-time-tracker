from datetime import date
from pathlib import Path

from ics_time_tracker import (
    Categorizer,
    Category,
    ExcludedPeriod,
    distribute_misc,
    effective_weeks,
    extract_misc,
    load_events,
    raw_weeks,
)

FIXTURE = Path(__file__).parent / "fixtures" / "sample.ics"


def test_load_events_respects_date_range():
    events = load_events(FIXTURE, date(2026, 1, 1), date(2026, 1, 31))
    # The Feb 1 "Unrelated errand" event should be excluded.
    assert len(events) == 3


def test_categorize_and_hours():
    events = load_events(FIXTURE, date(2026, 1, 1), date(2026, 1, 31))
    categories = [
        Category(name="15-122", patterns=[r"15-122"], group="academic"),
        Category(
            name="Lunabotics",
            patterns=[r"Lunabotics"],
            group="extracurricular",
            subtract_excluded_periods=False,
        ),
    ]
    result = Categorizer(categories).categorize(events)

    assert result.totals["15-122"] == 1.0
    assert result.totals["Lunabotics"] == 1.5
    assert "Study sesh" in result.unmatched
    assert result.unmatched["Study sesh"] == 2.0


def test_first_match_wins():
    events = load_events(FIXTURE, date(2026, 1, 1), date(2026, 1, 31))
    # A broad pattern listed first should "steal" every event containing an
    # "L"/"l" -- including "15-122 Lecture" (capital L) and "Lunabotics
    # Meeting" -- leaving nothing for the more specific pattern listed second.
    categories = [
        Category(name="Anything with an L", patterns=[r"[Ll]"], group="academic"),
        Category(name="Lunabotics", patterns=[r"Lunabotics"], group="extracurricular"),
    ]
    result = Categorizer(categories).categorize(events)
    assert result.totals["Anything with an L"] == 2.5  # 1.0h Lecture + 1.5h Lunabotics
    assert result.totals["Lunabotics"] == 0.0


def test_extract_and_distribute_misc():
    events = load_events(FIXTURE, date(2026, 1, 1), date(2026, 1, 31))
    categories = [Category(name="15-122", patterns=[r"15-122"], group="academic")]
    result = Categorizer(categories).categorize(events)

    misc_total, misc_detail = extract_misc(result.unmatched, [r"^Study"])
    assert misc_total == 2.0
    assert misc_detail == {"Study sesh": 2.0}

    distribution = distribute_misc(misc_total, {"15-122": result.totals["15-122"]})
    assert distribution["15-122"] == 2.0


def test_distribute_misc_handles_zero_base():
    assert distribute_misc(5.0, {"A": 0.0, "B": 0.0}) == {"A": 0.0, "B": 0.0}


def test_raw_and_effective_weeks():
    start, end = date(2026, 1, 1), date(2026, 1, 31)
    rw = raw_weeks(start, end)
    assert round(rw, 2) == round(31 / 7, 2)

    excluded = [ExcludedPeriod(name="Break", start=date(2026, 1, 10), end=date(2026, 1, 16))]
    ew = effective_weeks(start, end, excluded)
    assert round(rw - ew, 2) == 1.0


def test_excluded_period_weeks_override():
    period = ExcludedPeriod(
        name="Carnival", start=date(2026, 4, 9), end=date(2026, 4, 11), weeks=0.5
    )
    assert period.week_count() == 0.5
