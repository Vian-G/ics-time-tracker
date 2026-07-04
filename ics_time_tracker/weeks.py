"""
Compute how many weeks are in a date range, optionally with excluded
periods (Spring Break, Carnival, holidays, ...) subtracted out.
"""

from dataclasses import dataclass
from datetime import date
from typing import List, Optional


@dataclass
class ExcludedPeriod:
    """
    A stretch of time to optionally exclude from a "hours per week"
    denominator -- e.g. Spring Break or a half-week holiday.

    By default the week count is computed as (days_in_period / 7), but you
    can override it with an explicit `weeks` value, which is useful for
    something like a 2-day no-class stretch that you want to count as
    "half a week" rather than its literal ~0.29 weeks.
    """

    name: str
    start: date
    end: date
    weeks: Optional[float] = None

    def week_count(self) -> float:
        if self.weeks is not None:
            return self.weeks
        days = (self.end - self.start).days + 1
        return days / 7


def raw_weeks(start: date, end: date) -> float:
    """Number of weeks in [start, end], inclusive of both endpoints."""
    days = (end - start).days + 1
    return days / 7


def effective_weeks(start: date, end: date, excluded: List[ExcludedPeriod]) -> float:
    """raw_weeks(start, end) minus every excluded period's week_count()."""
    return raw_weeks(start, end) - sum(period.week_count() for period in excluded)
