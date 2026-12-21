# Tasks

## 1. Fit check

- [x] 1.1 Add a pure function in `src/plan.py` (or a helper it calls) that takes a part's
  `dimensions` and a `build_volume_mm` dict and returns whether the part fits any
  axis-aligned permutation of the volume.
- [x] 1.2 In `validate_plan`, when `profile.json` beside the plan declares `build_volume_mm`,
  append one error per oversize part naming the part id, its dimensions and the volume.
  Skip silently when the profile or the field is absent.
- [x] 1.3 Add cases to `tests/test_plan.py`: taller than Z (fails), fits rotated (passes),
  no profile (skipped), unsplit plan output unchanged.

## 2. Planning prompt

- [x] 2.1 Add a numbered rule to `prompts/planning.md` after the last existing rule: split
  every oversize part into sections that fit `build_volume_mm`, join them with joint blocks
  on the cut faces, and record cut planes and assembly order in `planning_notes`.
- [x] 2.2 Confirm the new rule number is unique in `prompts/planning.md` (planning-phase
  spec requirement).
- [x] 2.3 Check `src/render_prompt.py` output still contains the profile JSON with
  `build_volume_mm` for the planner (no code change expected).

## 3. Documentation and gates

- [x] 3.1 Update `reference/scripts.md` for the new validation error if a public symbol is
  added; regenerate `SYMBOLS.md` with `uv run python src/gen_symbols.py`.
- [x] 3.2 Run `uv run ruff check src tests evals`, `uv run ruff format --check src tests evals`,
  `uv run vulture`, and `uv run pytest tests/test_plan.py`.
