"""
Match calendar events against named categories using regex patterns on the
event title, and tally up the hours.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Category:
    """
    A named bucket (a class, a club, a "misc" bucket, whatever) defined by
    a list of regex patterns. Patterns are matched case-insensitively
    against each event's SUMMARY; if any pattern matches, the event belongs
    to this category.

    `group` is a free-form label ("academic", "extracurricular", ...) used
    purely for organizing the report -- it has no effect on matching.

    `subtract_excluded_periods` controls whether this category's
    hours-per-week average is computed using the raw calendar span, or the
    span with break/holiday weeks subtracted out. This matters a lot in
    practice: a class stops during Spring Break, but a robotics team
    building for a competition often doesn't.
    """

    name: str
    patterns: List[str]
    group: str = "uncategorized"
    subtract_excluded_periods: bool = True
    _compiled: List[re.Pattern] = field(default_factory=list, repr=False, compare=False)

    def __post_init__(self):
        self._compiled = [re.compile(p, re.IGNORECASE) for p in self.patterns]

    def matches(self, text: str) -> bool:
        return any(p.search(text) for p in self._compiled)


@dataclass
class CategorizeResult:
    """Output of running a Categorizer over a list of events."""

    totals: Dict[str, float]
    detail: Dict[str, Dict[str, float]]
    unmatched: Dict[str, float]
    unmatched_events: list


class Categorizer:
    """
    Sorts events into categories. Categories are checked in the order
    they're given, and the *first* match wins -- so list more specific
    patterns before broad/greedy ones (e.g. a specific course code before a
    generic word like "lab").

    Events that match no category end up in `.unmatched`, which is useful
    both as a sanity check (skim it for anything that should've matched)
    and as the source pool for misc-time extraction (see misc_time.py).
    """

    def __init__(self, categories: List[Category]):
        self.categories = categories

    def categorize(self, events) -> CategorizeResult:
        from .loader import event_summary, event_hours

        totals = {c.name: 0.0 for c in self.categories}
        detail: Dict[str, Dict[str, float]] = {c.name: {} for c in self.categories}
        unmatched: Dict[str, float] = {}
        unmatched_events = []

        for event in events:
            summary = event_summary(event)
            hours = event_hours(event)

            matched_category = None
            for category in self.categories:
                if category.matches(summary):
                    matched_category = category
                    break

            if matched_category is not None:
                totals[matched_category.name] += hours
                detail[matched_category.name][summary] = (
                    detail[matched_category.name].get(summary, 0.0) + hours
                )
            else:
                unmatched[summary] = unmatched.get(summary, 0.0) + hours
                unmatched_events.append(event)

        return CategorizeResult(totals, detail, unmatched, unmatched_events)
