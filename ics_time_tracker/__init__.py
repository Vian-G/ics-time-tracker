"""
ics-time-tracker
=================

Turn a raw .ics calendar export into a breakdown of how many hours you
actually spent on each class or activity, with support for excluding
break weeks and folding in "misc" unlabeled study time.

See README.md for usage. The pieces you're most likely to import directly:

    from ics_time_tracker import load_events, Category, Categorizer
"""

from .loader import load_events, event_hours, event_summary, event_date
from .categorizer import Category, Categorizer, CategorizeResult
from .weeks import ExcludedPeriod, raw_weeks, effective_weeks
from .misc_time import extract_misc, distribute_misc

__version__ = "0.1.0"

__all__ = [
    "load_events",
    "event_hours",
    "event_summary",
    "event_date",
    "Category",
    "Categorizer",
    "CategorizeResult",
    "ExcludedPeriod",
    "raw_weeks",
    "effective_weeks",
    "extract_misc",
    "distribute_misc",
]
