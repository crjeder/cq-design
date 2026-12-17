# Tasks

## 1. Measurement module

- [x] 1.1 Add `src/measure_brep.py` with `min_distance(a, b)`, `intersection_volume(a, b)`, `volume(a)` on CadQuery shapes. Verify: `tests/test_measure_brep.py` on two boxes with a known 0.2 mm gap, a known overlap volume and a known volume.

## 2. Evaluation and reporting

- [x] 2.1 In `src/run_model_shim.py`, after the script runs, evaluate `ns.get("CHECKS")` for kinds clearance/overlap/volume, resolving shapes by variable name, and write failures (plus unknown kind/name cases) to `checks_result.json`. Verify: test 2.3.
- [x] 2.2 In `src/run_cadquery_model.py`, add a helper that reads `checks_result.json` into `check_failed` entries (`type`, `message` naming the check with measured value and bounds, `hint`), appended after the BRep block without touching `success`. Verify: test 2.3.
- [x] 2.3 Add `tests/test_model_checks.py` running real scripts: failing clearance gives exactly one `check_failed` naming the check and `success: true`; passing check gives none; unknown variable gives a `check_failed`; no `CHECKS` gives unchanged output. Run `uv run pytest tests/test_model_checks.py`.

## 3. Docs

- [x] 3.1 Add the no-loosening rule to `prompts/builder.md` and a short `CHECKS` usage example. Verify: test asserting the rule text is present.
- [x] 3.2 Document `CHECKS`, the three kinds and `check_failed` in `reference/scripts.md`; add `measure_brep.py` to `FILES.md`. Verify: `uv run pytest tests/` passes (doc-index tests).
