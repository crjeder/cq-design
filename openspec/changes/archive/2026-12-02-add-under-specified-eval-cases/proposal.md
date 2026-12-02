## Why

Every case in `evals/cases/` is fully specified, so no change to elicitation or the
assume-vs-ask policy can regress and the scorecard cannot see one. That blocks the
assumption-pinning work and `spec audit`, which need a measurable ask/assume signal first.
Tracks GitHub issue #351.

## What Changes

- Add 4 under-specified eval cases whose `request.md` each omits one named category: missing
  dimension, conflicting constraint, unstated frame, unstated fit/load.
- Add 2 well-specified control cases where asking is wrong.
- `case.json` gains an optional `expect` block: `{"ask": true|false, "category": "<name>"}`.
- `evals/run_evals.py` scores `asked_when_needed` and `asked_when_not` per case from the run's
  `request_log` `clarification` entries, and aggregates them as two separate rates so asking
  about everything cannot win.
- The unattended `--generate` prompt tells the agent to record the question it would have asked
  as a `clarification` entry, then proceed on a stated assumption (instead of "never ask").
- Scorecard JSON and markdown print both rates.
- `tests/test_eval_corpus.py` validates the `expect` block; `tests/test_run_evals.py` scores a
  fixture run.
- The corpus size bound (8-15 cases) is raised to fit the 6 new cases.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `eval-harness`: the canonical corpus gains under-specified and control cases with an `expect`
  block, and the scorecard gains the `asked_when_needed` / `asked_when_not` rates.

## Impact

- `evals/cases/` (6 new directories), `evals/run_evals.py`, `evals/README.md`.
- `tests/test_eval_corpus.py`, `tests/test_run_evals.py`.
- `reference/` and `FILES.md` only if the case layout or script contract text changes.
- No change to `src/` pipeline scripts or the `request_log` schema.
- `assumption` entries (assume-vs-ask item 5) are out of scope until that lands; scoring reads
  `clarification` entries only.
