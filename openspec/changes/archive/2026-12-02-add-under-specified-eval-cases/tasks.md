## 1. Corpus

- [x] 1.1 Add 4 under-specified case dirs under `evals/cases/` (`request.md` + `case.json` with `expect`), one per category: missing dimension, conflicting constraint, unstated frame, unstated fit/load
- [x] 1.2 Mark 2 existing well-specified cases (`boss-plate`, `l-bracket`) as controls with `expect: {"ask": false}` (already full: `request.md`, `BUILD_PLAN.json` passing `plan.py validate`, golden STL, `case.json` with `expect: {"ask": false}`)

## 2. Runner

- [x] 2.1 In `run_evals.py`, add a helper that reads the run's `BUILD_PLAN.json` `request_log` and returns whether any `clarification` entry exists (missing file/key = False)
- [x] 2.2 In `score_case`, add `asked_when_needed` / `asked_when_not` from `expect`; skip chamfer when `expect.ask` is true and the case has no `BUILD_PLAN.json`
- [x] 2.3 In `aggregate`, add the two separate means; in `render_markdown`, print both rates
- [x] 2.4 In `generate_case`, use the "log a clarification, then assume" prompt when the case has `expect`; leave other prompts unchanged
- [x] 2.5 Update the module docstring and `evals/README.md` (`expect` block, the two rates, the clarification-entry convention)

## 3. Tests

- [x] 3.1 `tests/test_eval_corpus.py`: validate `expect` shape and categories, require 4 ask cases covering each category once and at least 2 controls, relax self-containment for ask cases, raise the case-count cap
- [x] 3.2 `tests/test_run_evals.py`: fixture run scoring both rates, a control that asks raising `asked_when_not`, missing plan counted as not asked, legacy case prompt unchanged
- [x] 3.3 Run `uv run pytest tests/test_eval_corpus.py tests/test_run_evals.py` and `uv run ruff check evals tests`

## 4. Docs

- [x] 4.1 Update `FILES.md` and `reference/scripts.md`/`evals/README.md` where the case layout or scorecard fields are listed
- [x] 4.2 Mark the "Under-specified eval cases" item done in `documentation/todo-evals-telemetry.md`
