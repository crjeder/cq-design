# Tasks

## 1. Classify API errors

- [x] 1.1 In `src/run_model_shim.py`, catch the four exception classes around `runpy.run_path`, emit the `api_error` record (generic hint, `message`, `line`) and re-raise; in `src/run_cadquery_model.py`, append that record instead of calling `_translate_stderr`. Verify with tests in `tests/test_run_wrapper.py`: a `None + 1` script gives one `api_error` with the right `line` and no `occ_exception`, and the existing `_translate_stderr` tests pass unchanged.

## 2. Truthful hints

- [x] 2.1 Add close-match suggestions for missing attributes and imports on `cadquery` / `blocks` objects. Verify with end-to-end tests: `cq.Workplane().extrud(1)` names `extrude`, `from blocks import filet_box` names `fillet_box`.
- [x] 2.2 Add the signature lookup for argument `TypeError`s. Verify with end-to-end tests: `box(1, 1, lenght=2)` shows `Workplane.box(` with `length`, `width`, `height`; a script-local function with a wrong keyword gets the generic hint.

## 3. Documentation and checks

- [x] 3.1 Document `api_error` (including `line`) in the `run_cadquery_model.py` and `run_model_shim.py` rows of `reference/scripts.md`, and verify both rows mention it.
- [x] 3.2 Run `uv run pytest tests/test_run_wrapper.py`, the ruff pair, `uv run vulture`, `uv run pylint src` and `uv run python src/gen_symbols.py`, and verify all are clean.
