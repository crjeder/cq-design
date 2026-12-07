## Context

`attempt_metrics` in `evals/run_evals.py` receives `read_attempts()`, which folds records by `(part_id, attempt)` keeping the last. `log.audit_fail` appends a `visual_mismatch` / `outcome: fail` record for the same attempt, so the folded view cannot tell "script crashed" from "script ran, visuals wrong". `read_attempt_records()` already returns the raw records.

## Goals / Non-Goals

**Goals:**
- One new KPI, `first_attempt_executable_rate`, per case and aggregate, in `scorecard.json` and `scorecard.md`.

**Non-Goals:**
- Changing `first_shot_rate`, `attempts.jsonl` format, or the wrapper contract.
- Classifying syntax errors vs. runtime errors (the issue title says "syntax pass rate" but the stated source is `success` / `errors`; error types stay in `error_types`).

## Decisions

- **Raw records, first per part.** Take the first record in file order per `part_id`; executable iff `outcome == "pass"`. The wrapper writes the base record before any audit follow-up, so first-in-file is the wrapper result. Using "first per part" instead of "attempt == 1" also covers parts first built at a later plan revision. Alternative: fold, then check `error_types` for `visual_mismatch`; rejected as it misses the base record when a visual failure overwrote it.
- **Compute inside `attempt_metrics`.** `score_case` passes `read_attempt_records()` as an optional `raw` argument: `attempt_metrics(attempts, prices, recorded_cost, raw=None)`. When `attempts` is None the key is None.
- **Aggregate with existing `mean_of`.** No new helper.

## Risks / Trade-offs

- [Retried wrapper runs within one attempt append further base records] -> only the first record per part is read, which is the true first try.
- [Parts without telemetry are absent from the denominator] -> same as `first_shot_rate`.
