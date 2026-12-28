# Proposal

## Why

A failed fillet or chamfer comes back as one generic hint (`fillet_failure`, or `native_crash`)
that names neither the failing edges nor a radius that would work. The builder then guesses or
lowers the radius on every edge (issue #456).

## What Changes

- New `src/fillet_probe.py`: re-runs a failed part script, captures the failing
  `fillet`/`chamfer` call, and reports the edges that fail alone, the pairs that fail together,
  and the largest size that passes for the whole edge set.
- `run_cadquery_model.py` runs the probe when a run fails with a fillet/chamfer-type error and
  appends the findings to that error's `hint`. JSON contract keys and error types are unchanged.
- Unlike the issue sketch, the probe takes no `--param` or edge-selector input: the wrapper has
  neither. The probe reads the edges from the failing call itself.

## Capabilities

### New Capabilities
- `fillet-diagnosis`: per-edge diagnosis of a failed fillet or chamfer in a part script.

### Modified Capabilities

## Impact

- `src/run_cadquery_model.py` (failure path), new `src/fillet_probe.py`,
  `src/bundle_project.py` (`BUNDLE_MODULES`), `reference/scripts.md`, `FILES.md`, `SYMBOLS.md`,
  new `tests/test_fillet_probe.py`.
- Failed fillet/chamfer runs take longer (a second script run plus trials, time-bounded).
  Successful runs are unaffected.
