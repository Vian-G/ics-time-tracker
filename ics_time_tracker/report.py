"""
Render a CategorizeResult (plus weeks/misc-time info) as a human-readable
report, either as Markdown (for reading, or dropping straight into a repo
README/wiki) or CSV (for spreadsheets).
"""

import csv
import io
from datetime import date
from typing import Dict, List

from .categorizer import Category, CategorizeResult
from .weeks import ExcludedPeriod, effective_weeks, raw_weeks


def render_markdown(
    categories: List[Category],
    result: CategorizeResult,
    start: date,
    end: date,
    excluded_periods: List[ExcludedPeriod],
    misc_total: float = 0.0,
    misc_detail: Dict[str, float] = None,
    misc_distribution: Dict[str, float] = None,
    show_unmatched: bool = False,
) -> str:
    misc_detail = misc_detail or {}
    misc_distribution = misc_distribution or {}

    lines = []
    rw = raw_weeks(start, end)

    lines.append(f"# Time Report: {start.isoformat()} to {end.isoformat()}")
    lines.append("")
    lines.append(f"- Raw calendar span: **{rw:.2f} weeks**")
    for period in excluded_periods:
        lines.append(
            f"- Excluding **{period.name}** ({period.start} to {period.end}): "
            f"-{period.week_count():.2f} weeks"
        )
    lines.append("")

    groups = sorted({c.group for c in categories})
    for group in groups:
        group_categories = [c for c in categories if c.group == group]
        subtract = any(c.subtract_excluded_periods for c in group_categories)
        weeks_for_group = (
            effective_weeks(start, end, excluded_periods) if subtract else rw
        )

        lines.append(f"## {group.title()}")
        lines.append(
            f"_Denominator: {weeks_for_group:.2f} weeks "
            f"({'break weeks excluded' if subtract else 'break weeks included'})._"
        )
        lines.append("")
        lines.append("| Category | Labeled Hours | Misc Study (+) | Total Hours | Hrs/Week |")
        lines.append("|---|---|---|---|---|")

        group_total = 0.0
        group_misc = 0.0
        group_labeled = 0.0
        for c in group_categories:
            labeled = result.totals[c.name]
            misc_add = misc_distribution.get(c.name, 0.0)
            total = labeled + misc_add
            group_total += total
            group_misc += misc_add
            group_labeled += labeled
            lines.append(
                f"| {c.name} | {labeled:.2f} | {misc_add:.2f} | {total:.2f} | "
                f"{total / weeks_for_group:.2f} |"
            )

        lines.append(
            f"| **Total** | **{group_labeled:.2f}** | **{group_misc:.2f}** | "
            f"**{group_total:.2f}** | **{group_total / weeks_for_group:.2f}** |"
        )
        lines.append("")

    if misc_total:
        lines.append("## Misc / Unattributed Study Time")
        lines.append(
            f"Total identified: **{misc_total:.2f} hours**, distributed proportionally "
            f"across the group above."
        )
        lines.append("")
        lines.append("<details><summary>Component events</summary>")
        lines.append("")
        for title, hours in sorted(misc_detail.items(), key=lambda kv: -kv[1]):
            lines.append(f"- {hours:.2f}h — {title}")
        lines.append("")
        lines.append("</details>")
        lines.append("")

    if show_unmatched:
        lines.append("## Uncategorized Events")
        lines.append(
            "_These didn't match any pattern in your config. Skim this list and "
            "add patterns for anything that should've been counted._"
        )
        lines.append("")
        for title, hours in sorted(result.unmatched.items(), key=lambda kv: -kv[1]):
            if hours > 0:
                lines.append(f"- {hours:.2f}h — {title}")
        lines.append("")

    return "\n".join(lines)


def render_csv(
    categories: List[Category],
    result: CategorizeResult,
    misc_distribution: Dict[str, float] = None,
) -> str:
    misc_distribution = misc_distribution or {}

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["group", "category", "labeled_hours", "misc_hours", "total_hours"])

    for c in categories:
        labeled = result.totals[c.name]
        misc_add = misc_distribution.get(c.name, 0.0)
        writer.writerow(
            [c.group, c.name, f"{labeled:.2f}", f"{misc_add:.2f}", f"{labeled + misc_add:.2f}"]
        )

    return output.getvalue()
