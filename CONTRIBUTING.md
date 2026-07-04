# Contributing

PRs and issues welcome! A few notes to keep things easy to review:

1. **Setup**
   ```bash
   git clone https://github.com/<you>/ics-time-tracker.git
   cd ics-time-tracker
   pip install -e ".[dev]"
   ```

2. **Run tests before opening a PR**
   ```bash
   pytest -v
   ```

3. **Adding features**: this project intentionally stays small and
   dependency-light (`icalendar`, `recurring_ical_events`, `PyYAML`). If a
   change needs a new dependency, explain why in the PR description.

4. **Config-driven, not hardcoded**: the whole point of this tool is that
   nobody has to edit Python to point it at their own classes. If you're
   fixing a bug in categorization logic, make sure it still works for an
   arbitrary user config, not just the example in `examples/`.

5. **New example configs are welcome** -- if you build a config for a
   different school/situation (e.g. a quarter-system school, a semester
   with a different break structure), feel free to add it under
   `examples/` alongside `vian_spring_2026.yaml`.
