# Tasks

## 1. Cut-depth predicate

- [x] 1.1 Add `check_cut_depth(body, depth, axis, label="")` to `src/cq_verify.py`; verify `tests/test_cq_verify.py` covers the cut-deeper and within-body scenarios
- [x] 1.2 Add a `cut_depth` entry to `_VERIFY_HINTS` in `src/run_cadquery_model.py`; verify `_translate_stderr` maps `[cq-verify:cut_depth:x]` to type `cut_depth` in `tests/test_run_wrapper.py`

## 2. Hole-on-face predicate

- [x] 2.1 Add `check_hole_on_face(body, center, diameter, face_selector, label="")` to `src/cq_verify.py`; verify `tests/test_cq_verify.py` covers the overhang and inside-face scenarios
- [x] 2.2 Add a `hole_outside_face` entry to `_VERIFY_HINTS`; verify `_translate_stderr` maps the marker in `tests/test_run_wrapper.py`

## 3. Finishing-pass pre-kernel check

- [x] 3.1 Extract the adjacent-edge limit in `src/cq_verify.py` into a function over an explicit edge list, with `check_fillet` / `check_chamfer` calling it; verify `uv run python -m pytest tests/test_cq_verify.py` still passes
- [x] 3.2 In `Part._finish` (`src/blocks/part.py`), before each fillet or chamfer, raise `finishing_probe_failed` naming the edge set, size and limit when size >= limit; verify a new test in `tests/test_step_part.py` (20 x 10 x 5 slab, `edges: {"vertical": 6.0}`, upright) matches `finishing_probe_failed.*plate\.vertical` and `limit 5.00`, and the existing finishing tests in that file still pass

## 4. End-to-end and docs

- [x] 4.1 Add an end-to-end test in `tests/test_run_wrapper.py` where an over-deep cut runs through `run_cadquery_model.py` and yields `errors[0].type == "cut_depth"` with a hint and no `occ_exception`; verify the test passes with `uv run pytest tests/test_run_wrapper.py`
- [x] 4.2 Update the `cq_verify` line in `FILES.md` (and any `reference/scripts.md` entry listing its helpers) to name the new helpers; verify with `grep -n "check_cut_depth" FILES.md`
