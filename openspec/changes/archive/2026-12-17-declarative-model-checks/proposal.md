# Proposal

## Why

Fit and volume constraints ("lid clears tub by 0.15 to 0.25 mm") live in `acceptance.json`, `interfaces[]`, probes and the quality gate, never next to the geometry. An edit that breaks one is only caught if a downstream gate happens to cover it. Issue #460 asks for a lightweight way to declare such checks in the part script and have them re-measured on every build.

## What Changes

- A part script may define a module-level `CHECKS` list of dicts (kinds: `clearance`, `overlap`, `volume`). The run shim evaluates them against the script's own named shapes after the script runs, using B-rep measurement.
- `run_cadquery_model.py` reports each failed check as one `errors` entry with `type: "check_failed"` naming the check. It is a warning: `success` stays true.
- New `src/measure_brep.py` supplies the B-rep measurements (min distance, intersection volume, volume). Issue #4 is the declared owner of this module but it does not exist in the repo; this change adds the minimal version it needs (see design.md).
- `prompts/builder.md` gains the rule: a failing check is fixed in the model; bounds are never loosened or renamed to clear a warning.
- Documented in `reference/scripts.md`.
- Non-goal: a full `checks()` export, and the `thin` kind (no B-rep wall-thickness primitive exists; the mesh `--wall-min` path already covers walls). Deferred.

## Capabilities

### New Capabilities
- `model-checks`: declarative `CHECKS` in a part script, their kinds, evaluation on every run, and the builder rule against loosening bounds.

### Modified Capabilities
- `structured-errors`: adds the non-blocking `check_failed` error type.

## Impact

- `src/run_model_shim.py` (evaluate CHECKS, write sidecar), `src/run_cadquery_model.py` (sidecar to `errors`), new `src/measure_brep.py`, `prompts/builder.md`, `reference/scripts.md`, `FILES.md`, `tests/`.
- JSON contract keys unchanged; only a new `errors[].type` value.
