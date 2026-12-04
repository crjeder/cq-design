## Why

The part loop is the most context-heavy phase: every builder prompt is rendered with the
full CadQuery reference, FDM guidelines, engineering rules and pitfalls, and each retry
re-renders all of it. Nothing tracks how many tokens a part or phase has already spent, so a
stuck part keeps paying full price per attempt until the user notices the bill. Issue #432
asks for a per-phase / per-part cap and for trimming prompt content when the budget runs low.
CadAgent (MIT, rated High in `documentation/related_projects.md`) solves the same problem
with a rough token estimator, a priority-ordered trim, and state-dependent ("progressive")
context injection; the estimator and the trim ordering port directly. Relates to #358
(context creep) and #349 (telemetry).

## What Changes

- Add `src/token_budget.py` (stdlib only): `estimate_tokens(text)` (chars per token, CJK
  aware, adapted from CadAgent `core/token_budget.py`), a priority-ordered `fit_sections()`
  that sheds optional prompt sections until a prompt fits a token cap, and a `report` CLI
  that sums rendered-prompt tokens per part and per phase from `build/attempts.jsonl` and
  compares them with the configured caps.
- `render_prompt.py builder` reads caps from `skill_config.json` (new optional `budget`
  block; no new CLI flag), lowers its effective cap to the part's
  remaining budget, sheds optional sections in a fixed order, and prints `tokens`,
  `trimmed` (names of shed sections) and `budget_exhausted` in its JSON.
- Progressive injection: attempt 1 gets the full reference set; a re-attempt keeps only the
  reference sections relevant to the recorded `error_types` of the previous attempts, plus
  the pitfalls line (CadAgent's "inject guidance per agent state" rule, applied to the
  attempt history this skill already logs).
- `skill/phase3_build.md` gains a Budget section: read `budget_exhausted`, stop the part,
  and ask the user (raise cap, accept as is, or revise the plan) instead of looping.
- Not changed: required prompt content (part spec, stages, validate commands, return
  contract) is never shed; no hard abort; no new telemetry fields (`prompt_chars` already
  exists).

## Capabilities

### New Capabilities
- `prompt-token-budget`: token estimation, per-part and per-phase prompt-token caps from
  skill config, priority-ordered trimming of optional builder-prompt sections, attempt-aware
  progressive context injection, and a budget report.

### Modified Capabilities
<!-- None: attempt-telemetry already records prompt_chars; this change only reads it. -->

## Impact

- New: `src/token_budget.py`, `tests/test_token_budget.py`.
- Modified: `src/render_prompt.py` (builder path), `src/skill_config.default.json` (optional
  `budget` block), `skill/phase3_build.md`, `reference/scripts.md`, `FILES.md`,
  `documentation/related_projects.md` and its TODO entry (mark #432 done).
- Real billed usage stays session-level (`build/cost.json`); the caps are on rendered-prompt
  tokens because per-part billed tokens are not observable from inside a session.
- Attribution: CadAgent is MIT; the ported estimator carries a source comment and credit.
- No new dependencies, no change to the JSON contract of `run_cadquery_model.py`.
