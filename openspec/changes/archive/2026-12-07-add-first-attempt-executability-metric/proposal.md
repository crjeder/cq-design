## Why

Issue #430: the scorecard's `first_shot_rate` mixes two things. It reads the folded `attempts.jsonl`, where a later visual-review follow-up (`visual_mismatch`) overwrites the wrapper's attempt-1 record. A script that ran cleanly but failed the visual audit therefore counts as a first-shot failure. Text-to-CadQuery (arXiv 2505.06507) reports plain executability separately; that is the remaining open item from `documentation/related_projects.md`.

## What Changes

- Add `first_attempt_executable_rate` per case: the share of parts whose first-written attempt record (the wrapper's `success` / `errors` outcome) is `pass`, read from the raw, unfolded `attempts.jsonl`.
- Aggregate it as a mean across cases, like `first_shot_rate`.
- Show it in the scorecard markdown (per-case `exec@1` column and in the aggregate line), next to the chamfer column.
- Null / `n/a` when telemetry is absent, matching the other attempt metrics.

## Capabilities

### New Capabilities

### Modified Capabilities
- `eval-harness`: adds a requirement for the first-attempt executability metric in the scorecard.

## Impact

- `evals/run_evals.py` (`attempt_metrics`, `score_case`, `aggregate`, `render_markdown`)
- `tests/test_run_evals.py`
- `evals/README.md` (metric description)
- No JSON-contract change to `run_cadquery_model.py`; no new telemetry.
