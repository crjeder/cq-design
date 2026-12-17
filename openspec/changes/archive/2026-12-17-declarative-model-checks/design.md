# Design

## Context

`run_model_shim.py` already executes the script via `runpy` and writes the sidecar `brep_check.json`, which `_brep_errors` in `run_cadquery_model.py` turns into `errors`. `success` is `returncode == 0` plus an allowlist of blocking types under `--strict`, so a new error type is non-blocking by default. `src/measure_brep.py` does not exist (grep of the repo is empty); Issue #4 is unmerged. Existing B-rep distance/intersection code lives in `src/interference.py` (`_intersection_volume`, `load_backend`).

## Goals / Non-Goals

**Goals:** declare checks beside geometry; same evaluation path on every run; warning only.
**Non-Goals:** `thin` kind; checks across parts (assembly gate owns that); plan-level checks.

## Decisions

- **Evaluate in the shim, not the wrapper.** The shapes only exist in the script namespace returned by `runpy.run_path`. The shim writes `checks_result.json` (list of failed checks); the wrapper maps it to `errors`, mirroring `brep_check.json`. Alternative: re-import the script in the wrapper, rejected (double execution).
- **Shapes by variable name** (`"a": "lid"`), resolved from the namespace, so entries stay JSON-like and the failure message can name them. Result-dict keys are not used because most scripts have a single `result`.
- **`measure_brep.py`: three functions** (`min_distance`, `intersection_volume`, `volume`) on `cq.Shape`s, reusing `interference._intersection_volume` where it fits. If Issue #4 lands first with a different API, adapt the shim call sites and drop this file.
- **Skip `thin`.** No B-rep wall-thickness primitive; faking one by sampling is speculative. The mesh `--wall-min` path stays the thin check.
- **Check evaluation errors become `check_failed`** (bad name/kind), never a crash, so a typo cannot fail a build.

## Risks / Trade-offs

- [Issue #4 conflict] -> keep `measure_brep.py` to the three functions; reconcile at merge.
- [Slow booleans on complex bodies] -> only `overlap` runs a boolean; `clearance` uses `BRepExtrema` distance. Checks are opt-in.
- [Warnings ignored] -> builder rule plus hint text; promoting to blocking is a later one-line allowlist change.

## Open Questions

- Should `check_failed` be promoted to blocking under `--strict`? Left non-blocking per the issue.
