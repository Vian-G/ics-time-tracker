"""
Command-line entry point.

Usage:
    ics-time-tracker path/to/calendar.ics path/to/config.yaml
    ics-time-tracker path/to/calendar.ics path/to/config.yaml --format csv -o report.csv
    ics-time-tracker path/to/calendar.ics path/to/config.yaml --show-unmatched
"""

import argparse
import sys
from datetime import date
from pathlib import Path

import yaml

from .categorizer import Category, Categorizer
from .loader import load_events
from .misc_time import distribute_misc, extract_misc
from .report import render_csv, render_markdown
from .weeks import ExcludedPeriod


def _parse_date(value) -> date:
    return date.fromisoformat(str(value))


def load_config(path: Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def build_categories(config: dict) -> list:
    categories = []
    for group_name, entries in config.get("categories", {}).items():
        for entry in entries:
            categories.append(
                Category(
                    name=entry["name"],
                    patterns=entry["patterns"],
                    group=group_name,
                    subtract_excluded_periods=entry.get(
                        "subtract_excluded_periods", group_name == "academic"
                    ),
                )
            )
    return categories


def build_excluded_periods(config: dict) -> list:
    return [
        ExcludedPeriod(
            name=p["name"],
            start=_parse_date(p["start"]),
            end=_parse_date(p["end"]),
            weeks=p.get("weeks"),
        )
        for p in config.get("excluded_periods", [])
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="ics-time-tracker",
        description=(
            "Analyze a .ics calendar export to see how many hours you actually "
            "spent on each class or activity, accounting for breaks and "
            "unlabeled study time."
        ),
    )
    parser.add_argument("ics_file", help="Path to your .ics calendar export")
    parser.add_argument(
        "config", help="Path to a YAML config file defining categories, date range, and breaks"
    )
    parser.add_argument(
        "--format", choices=["markdown", "csv"], default="markdown", help="Output format"
    )
    parser.add_argument("--output", "-o", help="Write the report to a file instead of stdout")
    parser.add_argument(
        "--show-unmatched",
        action="store_true",
        help="List events that didn't match any category (markdown format only) "
        "-- useful for refining your config",
    )
    args = parser.parse_args(argv)

    config = load_config(Path(args.config))

    start = _parse_date(config["date_range"]["start"])
    end = _parse_date(config["date_range"]["end"])
    excluded_periods = build_excluded_periods(config)
    categories = build_categories(config)

    if not categories:
        print("No categories defined in config -- nothing to report.", file=sys.stderr)
        return 1

    events = load_events(args.ics_file, start, end)
    result = Categorizer(categories).categorize(events)

    misc_total, misc_detail, misc_distribution = 0.0, {}, {}
    misc_cfg = config.get("misc_time")
    if misc_cfg:
        misc_total, misc_detail = extract_misc(result.unmatched, misc_cfg["patterns"])
        target_group = misc_cfg.get("distribute_to", "academic")
        base = {c.name: result.totals[c.name] for c in categories if c.group == target_group}
        misc_distribution = distribute_misc(misc_total, base)

    if args.format == "csv":
        report = render_csv(categories, result, misc_distribution)
    else:
        report = render_markdown(
            categories=categories,
            result=result,
            start=start,
            end=end,
            excluded_periods=excluded_periods,
            misc_total=misc_total,
            misc_detail=misc_detail,
            misc_distribution=misc_distribution,
            show_unmatched=args.show_unmatched,
        )

    if args.output:
        Path(args.output).write_text(report)
        print(f"Report written to {args.output}")
    else:
        print(report)

    return 0


if __name__ == "__main__":
    sys.exit(main())
