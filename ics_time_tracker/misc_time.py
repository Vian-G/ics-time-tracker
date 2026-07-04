"""
Handle "misc" time: events that clearly represent study/work time but
don't name a specific class or activity (e.g. "Lock In", "Study sesh").

The typical workflow is:
  1. Run events through a Categorizer -- anything that doesn't match a
     real category ends up in `result.unmatched`.
  2. Run `extract_misc()` over that unmatched pool with a second set of
     patterns to pull out the generic study/work entries.
  3. Run `distribute_misc()` to spread that pool of hours across your real
     categories, proportional to each one's already-labeled hours.
"""

import re
from typing import Dict, List, Tuple


def extract_misc(
    unmatched: Dict[str, float], misc_patterns: List[str]
) -> Tuple[float, Dict[str, float]]:
    """
    Given a dict of {event_title: hours} that didn't match any real
    category, pull out the ones that match `misc_patterns` (e.g. generic
    "study"/"lock in" language). Returns (total_hours, {title: hours}).
    """
    compiled = [re.compile(p, re.IGNORECASE) for p in misc_patterns]
    detail: Dict[str, float] = {}
    total = 0.0

    for title, hours in unmatched.items():
        if any(p.search(title) for p in compiled):
            detail[title] = hours
            total += hours

    return total, detail


def distribute_misc(misc_total: float, base_totals: Dict[str, float]) -> Dict[str, float]:
    """
    Spread `misc_total` hours across `base_totals` proportionally to each
    entry's existing share. E.g. if base_totals = {"A": 3, "B": 1} and
    misc_total = 4, "A" gets 3.0 and "B" gets 1.0 (A had 75% of the
    labeled hours, so it gets 75% of the misc pool).

    If base_totals sums to zero, returns all zeros rather than dividing
    by zero.
    """
    base_sum = sum(base_totals.values())
    if base_sum == 0:
        return {name: 0.0 for name in base_totals}
    return {name: misc_total * (hours / base_sum) for name, hours in base_totals.items()}
