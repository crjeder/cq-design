# prompt-token-budget Specification

## Purpose

Cap and report the rendered-prompt tokens spent on the part loop, and trim optional builder-prompt
reference sections (progressively, by attempt state) so a stuck part cannot keep paying full price
per attempt. Estimates only; billed cost stays session-level in `build/cost.json`.

## Requirements

### Requirement: Token estimate

The system SHALL provide `src/token_budget.py`, a stdlib-only module whose
`estimate_tokens(text)` returns an integer estimate of the tokens in `text`: non-CJK
characters at 4 per token and CJK characters at 1.5 per token, `0` for empty text and at
least `1` otherwise.

#### Scenario: English text
- **WHEN** `estimate_tokens` is given 400 ASCII characters
- **THEN** it returns 100

#### Scenario: CJK text counts higher
- **WHEN** `estimate_tokens` is given 30 CJK characters
- **THEN** it returns 20

#### Scenario: Empty text
- **WHEN** `estimate_tokens` is given an empty string
- **THEN** it returns 0

### Requirement: Budget configuration

The budget limits SHALL come from an optional `budget` object in `skill_config.json`
(working directory), falling back to `src/skill_config.default.json`, with integer keys
`prompt_tokens` (cap on one rendered builder prompt), `part_prompt_tokens` (cap on the
cumulative rendered-prompt tokens of one part across attempts) and `part_loop_tokens` (cap on
the sum over all parts). A missing or null key SHALL mean no limit.

#### Scenario: No budget block
- **WHEN** neither config file has a `budget` object
- **THEN** every limit is absent and no builder prompt is trimmed

#### Scenario: Local config overrides the default
- **WHEN** `skill_config.json` sets `budget.prompt_tokens` and the shipped default sets another value
- **THEN** the local value is used

### Requirement: Priority-ordered trimming of builder prompt sections

`render_prompt.py builder` SHALL shed optional prompt sections, whole and in the order
`FDM_GUIDELINES`, `ENGINEERING_RULES`, `CQ_REFERENCE`, until the estimated prompt tokens fit
the effective cap, replacing each shed section with a one-line pointer to its reference file.
The effective cap SHALL be the smallest of `prompt_tokens` and the part's remaining
`part_prompt_tokens`, and `part_loop_tokens` minus the part loop's spend before this attempt. The part spec,
stages, validate commands, return contract, `PITFALLS` and `BLOCK_SPECS` SHALL never be shed.
The command's JSON SHALL include `tokens` (estimate of the written prompt), `trimmed` (names
of shed sections, empty when none) and `budget_exhausted`.

#### Scenario: Prompt over the cap sheds lowest-value sections first
- **WHEN** a builder prompt exceeds `prompt_tokens` and removing `FDM_GUIDELINES` alone makes it fit
- **THEN** only `FDM_GUIDELINES` is replaced by a pointer, `trimmed` is `["FDM_GUIDELINES"]` and `budget_exhausted` is false

#### Scenario: Core alone exceeds the cap
- **WHEN** the cap is below the estimate of the prompt with every optional section shed
- **THEN** all three optional sections are shed, the prompt is still written, and `budget_exhausted` is true

#### Scenario: No limits configured
- **WHEN** no budget limit applies
- **THEN** the prompt is identical to the one rendered before this change and `trimmed` is empty

#### Scenario: Remaining part budget lowers the cap
- **WHEN** `part_prompt_tokens` is 20000 and the part's logged attempts already total 18000 tokens
- **THEN** the effective cap is 2000 and optional sections are shed accordingly

### Requirement: Progressive context injection on re-attempts

For attempt 1 of a part, `render_prompt.py builder` SHALL include every optional section that
the part's blocks select. For a later attempt whose part has recorded errors it SHALL keep an optional section only when an
`error_types` entry recorded for that part maps to it (overhang, thin-wall, sliver, bridge and
layer-height errors map to `FDM_GUIDELINES`; any other recorded error maps to
`CQ_REFERENCE`; `ENGINEERING_RULES` is kept only when the part has a `load`), replacing the
rest with the pointer line. An error type with no mapping SHALL
fall back to keeping `CQ_REFERENCE`.

#### Scenario: Overhang failure re-injects FDM guidance only
- **WHEN** attempt 2 is rendered and attempt 1 failed with `overhang_exceeded`
- **THEN** `FDM_GUIDELINES` is present and `ENGINEERING_RULES` and `CQ_REFERENCE` are replaced by pointers

#### Scenario: Revision without failures keeps everything
- **WHEN** attempt 2 is rendered because the user revised the plan and the part has no recorded errors
- **THEN** all sections selected by the part's blocks are present

#### Scenario: First attempt is unchanged
- **WHEN** attempt 1 is rendered
- **THEN** all sections selected by the part's blocks are present

#### Scenario: Unknown error type
- **WHEN** the previous attempt failed with an error type that has no mapping
- **THEN** `CQ_REFERENCE` is kept

### Requirement: Budget report

`token_budget.py report --attempts build/attempts.jsonl` SHALL print JSON giving, per part,
the number of attempts and the cumulative estimated prompt tokens (from each attempt's
`prompt_chars`, using the last line per `(part_id, attempt)`), the part-loop total, the
configured limits, and `over` flags for any exceeded limit. Attempts without `prompt_chars`
SHALL be listed in `unknown_attempts` and SHALL NOT count as zero.

#### Scenario: Part over its cap
- **WHEN** a part's attempts sum to more than `part_prompt_tokens`
- **THEN** that part's entry has `over: true` and the part-loop `over` flag reflects its own limit separately

#### Scenario: Attempt without a prompt size
- **WHEN** an attempt record has no `prompt_chars`
- **THEN** it is listed in `unknown_attempts` and adds nothing to the total, and the part total sums only the known attempts

### Requirement: Exhausted budget escalates to the user

`skill/phase3_build.md` SHALL instruct that when a render result carries
`budget_exhausted: true`, or the report shows a part `over`, the main session stops
re-dispatching that part and asks the user whether to raise the cap, accept the part as
built, or revise the plan.

#### Scenario: Exhausted part is not retried silently
- **WHEN** the builder render reports `budget_exhausted: true`
- **THEN** the skill text directs the session to ask the user before another attempt
