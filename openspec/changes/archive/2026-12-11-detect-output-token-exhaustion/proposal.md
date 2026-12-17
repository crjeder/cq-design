# Proposal

## Why

Issue #468 ("catch output token exceeded errors"): a `claude -p` run that stops because it
ran out of output tokens is not told apart from a normal finish. The generation runners
only look at `is_error` and the usage-limit markers, so a run cut off mid-script scores as
if the model had delivered a (broken or missing) CAD program, with no hint why. The user
wants no truncated CAD programs: the cause must be surfaced as a clear error naming its
source.

## What Changes

- Add one helper that inspects a parsed `claude -p --output-format json` envelope and
  returns a typed "output token limit reached" error (or `None`), including where the
  signal came from (envelope field and value).
- `evals/cadgenbench_run.py` and `evals/run_evals.py` call it after parsing the envelope,
  print a message that states the cause and the source, and record it in `cost.json`
  so scoring and later reports can tell a truncated run from a bad model.
- The CADGenBench runner treats a token-limit stop like a failed fixture (continue to the
  next one), not like a usage limit (which stops the whole run).
- `src/quality_gate.py` `_call_claude` (plain-text stdout, no envelope) is not changed
  unless the spike in design.md shows a reliable signal there.

## Capabilities

### New Capabilities

### Modified Capabilities
- `cadgenbench-headless-run`: runner reports an output-token stop with its source and marks the fixture.
- `eval-harness`: generation envelope capture records the output-token stop.

## Impact

- `evals/cadgenbench_run.py`, `evals/run_evals.py`, one new small module (see design.md).
- `reference/scripts.md` / `evals/README.md`: document the new `cost.json` key.
- New unit tests with a faked envelope; no model calls.
