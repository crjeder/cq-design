# Tasks

## 1. Probe

- [x] 1.1 Write `src/fillet_probe.py` (hook, trials, streaming report, budget, per design.md) and
  `tests/test_fillet_probe.py`: a 20x2x10 box with `|Z` edges at 3 mm reports them in
  `failing_alone` and a `max_radius` below 3 that builds a valid solid; the same for a chamfer; a
  fillet caught by the script yields no findings. Verify `uv run pytest tests/test_fillet_probe.py`.
- [x] 1.2 Add a test for a failing pair (two edges that pass alone and fail together) and for an
  exhausted budget giving `complete: false`; verify both pass.

## 2. Wrapper integration

- [x] 2.1 Call the probe from the failure path of `run_cadquery_model.py` and append its findings
  to the matching error's `hint`, telling the author to change only the named edges. Test: hint
  content, unchanged keys/type/exit code, no STL written, probe not run on success, and a probe
  that dies (simulated) still gives JSON output. Verify
  `uv run pytest tests/test_fillet_probe.py tests/test_run_wrapper.py`.
- [x] 2.2 Add `fillet_probe.py` to `BUNDLE_MODULES`, a contract entry in `reference/scripts.md`
  and a line in `FILES.md`; run `uv run python src/gen_symbols.py`. Verify the bundle tests pass.

## 3. Checks

- [x] 3.1 Verify `uv run ruff check src tests evals`, `uv run ruff format --check src tests evals`,
  `uv run vulture`, `uv run pylint src` and `uv run pytest tests/` pass.
