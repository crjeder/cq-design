# Tasks

## 1. Default build volume

- [x] 1.1 Add `build_volume_mm` 270 x 270 x 270 to `src/profile.default.json`; assert it in
      `tests/test_printer_profile_validate.py` and verify that file passes

## 2. Sections in bindings and part count

- [x] 2.1 Add `sections` to `acceptance_bindings` in `src/build_plan_schema.json`; in
      `oracle.check` validate it, subtract sections from `part_count`, skip the
      `dimensions` comparison for sectioned extents and add the hint to the unsectioned
      error; verify with new tests in `tests/test_oracle.py` for the spec scenarios
- [x] 2.2 List sections in the `plan.py summary` Acceptance section; verify with a test in
      `tests/test_plan.py`

## 3. Assembled measurement

- [x] 3.1 Pass `stl_dir` to the oracle stage and measure sectioned extents on the members'
      assembled STLs; verify in `tests/test_quality_gate_oracle.py` for met, short, too
      long, missing STL and a non-member part (no finding)
- [x] 3.2 Add to planning rule 19 in `prompts/planning.md`: list the sections in the
      binding of any `extent` or `part_count` statement; verify `tests/test_render_prompt.py`
      passes
- [x] 3.3 Document `sections` in the `src/oracle.py` row of `reference/scripts.md`

## 4. Integration

- [x] 4.1 Run `uv run pytest tests/` and the ruff, vulture and pylint gates from CLAUDE.md;
      refresh `SYMBOLS.md`; verify all pass
