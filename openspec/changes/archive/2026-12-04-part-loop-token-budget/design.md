## Context

`render_prompt.py builder` fills `prompts/builder.md` and `prompts/part.md` with
`FDM_GUIDELINES`, `ENGINEERING_RULES` and `CQ_REFERENCE` (already filtered by block tag via
`tagged_sections`), plus `PITFALLS` from `build/attempts.jsonl`. Every attempt re-renders the
same text. `attempts.jsonl` already stores `prompt_chars`; `build/cost.json` holds billed cost
per session (not per part). Claude cannot count its own tokens inside a session, so any cap
has to act on what the scripts control: the rendered prompt and the attempt log.

CadAgent's `core/token_budget.py` (MIT) supplies a CJK-aware `estimate_tokens` and a
phase-ordered `trim_messages`; its prompt layer injects guidance by agent state. The message
trimming itself does not apply (no chat history here); the estimator and the "shed in a fixed
priority order" idea do.

## Goals / Non-Goals

**Goals:**
- A deterministic token estimate for any rendered prompt.
- A per-part cap and a part-loop (phase 3) cap on cumulative rendered-prompt tokens, with a
  report of spend vs cap.
- Trim optional builder-prompt sections when a prompt exceeds its cap or the remaining budget.
- Re-attempts inject only reference sections relevant to the previous attempt's errors.
- A clear stop signal the skill prose turns into a user question.

**Non-Goals:**
- Counting real billed tokens per part (not observable; `build/cost.json` stays session-level).
- Trimming planning / research / sourcing / audit prompts, or caps on phases 1, 2, 4.
- Hard-aborting a build; the cap only trims and signals.
- Summarizing conversation history (CadAgent's phases 2-3); the builder is stateless per run.

## Decisions

**Estimator.** `estimate_tokens` = non-CJK chars / 4 + CJK chars / 1.5, copied in spirit from
CadAgent with a source comment. Alternative: a tokenizer library; rejected, adds a dependency
for a +-20% gain that a cap does not need. Caps are therefore approximate, stated as such.

**What the cap counts.** Rendered builder-prompt tokens per attempt, summed per part from
`prompt_chars` (tokens = estimate of the chars, so `report` does not re-read the prompt files).
Alternative: read billed cost from `cost.json`; rejected, it cannot be attributed to a part.
`prompt_chars` undercounts the work a builder does after the prompt (tool output, retries
inside an attempt), so the cap is a floor on spend; the default cap is set with that in mind.

**Config.** Optional `budget` block in `skill_config.json` / `skill_config.default.json`:
`{"part_prompt_tokens": N, "part_loop_tokens": N, "prompt_tokens": N}`. Absent or null key =
no limit (current behaviour). `role_model` already shows the lookup pattern (local
`skill_config.json` first, then the shipped default); `token_budget.load_budget()` reuses it.
Shipped default sets no limits except a generous `prompt_tokens`, so existing runs change only
by the trim of an unusually large prompt.

**Shed order.** Sections are shed whole, lowest value first: `FDM_GUIDELINES`,
`ENGINEERING_RULES`, `CQ_REFERENCE`. Each is replaced by a one-line pointer to the reference
file so the builder can read it on demand (progressive disclosure, not deletion). Never shed:
part spec, stages, validate commands, return contract, `PITFALLS`, `BLOCK_SPECS`. Alternative:
truncate each section head+tail as CadAgent's phase 4 does; rejected, a half reference table
misleads more than a pointer.

**Effective cap.** `min(prompt_tokens, part_prompt_tokens - spent_on_this_part)`. If the
non-sheddable core alone exceeds the effective cap, render the core anyway and set
`budget_exhausted: true`. Alternative: exit non-zero; rejected, the skill prose should decide,
and an exit code would look like a render failure.

**Progressive injection.** From attempt 2 on, `render_builder` looks at the part's folded
`error_types` (same `fold_attempts` call `pitfalls` uses). A static map in `token_budget.py`
sends error types to the sections they need (`overhang_exceeded`, `thin_interface`,
`sliver_fin`, `vertical_feature_below_layer`, `bridges_detected` -> `FDM_GUIDELINES`;
every other recorded error -> `CQ_REFERENCE`). `ENGINEERING_RULES` is kept only for a part
with a `load`. Sections not mapped are replaced by the pointer line. Attempt 1 is unchanged (full
set). The map covers only error names that exist in `run_cadquery_model.py` / `quality_gate.py`;
an unknown name falls through to "keep `CQ_REFERENCE`". Alternative: model-driven choice;
rejected, deterministic and testable beats a prompt rule here (CLAUDE.md "program vs prompt").

**Where the logic lives.** `fit_sections(sections, cap, shed_order)` and
`ERROR_SECTIONS` live in `src/token_budget.py`; `render_prompt.py` only builds the named
sections dict and calls it. `report` is a CLI subcommand of the same file reading
`build/attempts.jsonl` via `log._read_records` / `fold_attempts`.

## Risks / Trade-offs

- Estimate is rough -> caps are advisory; report labels figures `~tokens`.
- Shedding a reference the builder needed -> pointer line plus the retry reintroduces it via
  the error map; `trimmed` is logged in the render JSON so evals can correlate with failures.
- `prompt_chars` missing for inline runs (known gap, memory: attempts-log drops inline runs)
  -> report shows `n/a` for such parts and never counts them as zero spend.
- Default limits too tight/loose -> ship with no part/part-loop limit; tune from eval
  scorecard data before turning one on.

## Migration Plan

Additive. No `skill_config.json` is required; absent `budget` keeps today's output
byte-for-byte for prompts under the default `prompt_tokens`. Rollback = remove the `budget`
block.

## Open Questions

- Should the eval scorecard show the report? Left out; `report` JSON is easy to consume later.
- Should audit prompts (`render_audit`) share the cap? Deferred until builder numbers exist.
