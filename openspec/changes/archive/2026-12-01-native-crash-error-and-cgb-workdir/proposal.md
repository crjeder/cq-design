## Why

Two failure modes from CADGenBench runs are not handled by the scripts. An OCC crash (for
example a whole-body fillet) kills the model subprocess with no Python traceback, so
`run_cadquery_model.py` emits no typed error and the fix loop has nothing to act on. Separately,
a benchmark `--run-dir` placed under `.claude/` makes every Write/cp into `build/` hit the
sensitive-path block. Both belong in scripts, not in CLAUDE.md prose.

## What Changes

- `run_cadquery_model.py`: a non-zero return code with no recognized traceback or OCC exception
  yields a typed `native_crash` error with a hint ("fillet per prism before union").
- `run_cadquery_model.py`: the `probe_failed` hint for a solid count above 1 names edge-only
  contact and the 0.1 mm overlap fix.
- `evals/cadgenbench_run.py`: refuse a `--run-dir` that resolves under a `.claude` directory.

## Capabilities

### New Capabilities

### Modified Capabilities
- `structured-errors`: native crashes become a typed error; solid-count probe hint extended.
- `eval-harness`: the CADGenBench runner rejects a run directory under `.claude/`.

## Impact

`src/run_cadquery_model.py`, `evals/cadgenbench_run.py`, `reference/scripts.md` (error list),
tests in `tests/` and `evals/`. No JSON contract keys change; only a new error `type` value.
