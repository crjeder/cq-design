## 1. Token estimate and config

- [x] 1.1 Create `src/token_budget.py` with `estimate_tokens` (CJK-aware, credit CadAgent `core/token_budget.py`, MIT, in a source comment) and `load_budget()` (local `skill_config.json` then `src/skill_config.default.json`, missing/null key = no limit)
- [x] 1.2 Add an optional `budget` block to `src/skill_config.default.json` with only `prompt_tokens` set; update its `_comment`
- [x] 1.3 `tests/test_token_budget.py`: estimate (ASCII, CJK, empty) and config lookup (absent, local overrides default)

## 2. Trimming and progressive injection

- [x] 2.1 Add `fit_sections(sections, cap, shed_order)` and the `ERROR_SECTIONS` map to `src/token_budget.py`; verify every mapped error name exists in `src/run_cadquery_model.py` / `src/quality_gate.py`
- [x] 2.2 In `src/render_prompt.py`, make `part_spec` / `render_builder` expose `FDM_GUIDELINES`, `ENGINEERING_RULES`, `CQ_REFERENCE` as named sections, apply attempt-aware selection (attempt >= 2) then `fit_sections`, and emit `tokens`, `trimmed`, `budget_exhausted` in the builder JSON
- [x] 2.3 Compute the effective cap from `prompt_tokens`, remaining `part_prompt_tokens` and `part_loop_tokens` using the attempts log passed via `--attempts`
- [x] 2.4 Tests in `tests/test_token_budget.py` and `tests/test_render_prompt.py`: shed order, core-exceeds-cap, no-limits prompt identical to current output, remaining-budget cap, attempt 1 full set, overhang re-attempt, unknown error type

## 3. Report

- [x] 3.1 Add `report --attempts PATH` to `src/token_budget.py` (per-part tokens from the last record per `(part_id, attempt)`, part-loop total, limits, `over` flags, `unknown_attempts` for missing `prompt_chars`)
- [x] 3.2 Tests: part over cap, attempt without `prompt_chars` is `null` and not counted as zero

## 4. Skill text and docs

- [x] 4.1 Add a Budget section to `skill/phase3_build.md`: read `budget_exhausted` / report `over`, stop re-dispatching, ask the user (raise cap, accept as built, revise plan)
- [x] 4.2 Add `src/token_budget.py` and `tests/test_token_budget.py` to `FILES.md`; add the contract entry (CLI flags, JSON keys, new `budget` config block) to `reference/scripts.md`
- [x] 4.3 Update `documentation/related_projects.md` (CadAgent row Open note and the "CadAgent token budget management" TODO entry) to point at this change as done
- [x] 4.4 Run `uv run pytest tests/test_token_budget.py tests/test_render_prompt.py tests/test_log.py`, then `uv run ruff check src tests`
