## 1. Metric

- [x] 1.1 In `evals/run_evals.py`, add `first_attempt_executable_rate` to `attempt_metrics` (raw records, first per part; None when telemetry is unavailable) and pass raw records from `score_case`
- [x] 1.2 Add it to `aggregate` via `mean_of`
- [x] 1.3 Add an `exec@1` column and aggregate-line entry in `render_markdown`

## 2. Tests and docs

- [x] 2.1 In `tests/test_run_evals.py`, cover clean first run, first-run failure then pass, audit-fail overwrite (executable stays 1.0 while `first_shot_rate` is 0.0), missing telemetry, and aggregate
- [x] 2.2 Document the metric in `evals/README.md`
- [x] 2.3 Run `uv run pytest tests/test_run_evals.py`
