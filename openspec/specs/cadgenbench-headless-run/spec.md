# cadgenbench-headless-run Specification

## Purpose

The CADGenBench runner's unattended `claude -p` mode: per-run driver and role model
overrides, opt-in web tools, a run configuration record and a cost summary.

## Requirements

### Requirement: Runner overrides driver and role models per run

`evals/cadgenbench_run.py` SHALL accept `--model <id>` (default: its pinned `MODEL`) passed
to `claude --model`, and repeatable `--role-model ROLE=ID`. For each fixture it SHALL write
`<work>/skill_config.json` as the repo config with `models[ROLE]` replaced by each given
ID. The repo's own `skill_config.json` SHALL NOT be modified. A ROLE that is not a key of
`src/skill_config.default.json` `models` SHALL be rejected before any fixture runs.

#### Scenario: Research on a cheaper model
- **WHEN** the runner is given `--role-model research=claude-haiku-5-5`
- **THEN** each work dir's `skill_config.json` has `models.research` `claude-haiku-5-5`
  and every other role as in the repo config

#### Scenario: Unknown role
- **WHEN** the runner is given `--role-model reasearch=claude-haiku-5-5`
- **THEN** it exits non-zero naming the valid roles and generates nothing

### Requirement: Group shorthands set several roles at once

The runner SHALL accept `--planner-model`, `--coder-model`, `--validator-model` and
`--research-model`. Each SHALL set `models[ROLE]` for its roles: planner -> `planner`;
coder -> `part_author`, `fix_loop`; validator -> `auditor`, `oracle`; research ->
`sourcing`, `research`. Groups SHALL be applied before `--role-model`, so an explicit
`--role-model` for a role overrides its group.

#### Scenario: Four groups
- **WHEN** the runner is given `--planner-model A --coder-model B --validator-model C
  --research-model D`
- **THEN** the work-dir config has `planner` A; `part_author` and `fix_loop` B; `auditor`
  and `oracle` C; `sourcing` and `research` D

#### Scenario: Explicit role beats group
- **WHEN** given `--coder-model B --role-model fix_loop=inline`
- **THEN** `part_author` is B and `fix_loop` is `inline`

### Requirement: Web tools are opt-in

The `claude -p` allowlist SHALL include `WebSearch` and `WebFetch` only when `--allow-web`
is given. When given, the runner SHALL print a warning that the run is not comparable to a
public-inputs-only submission.

#### Scenario: Default run
- **WHEN** the runner is invoked without `--allow-web`
- **THEN** neither web tool is in `--allowedTools`

### Requirement: Run records its configuration and cost

Each generating invocation SHALL write `<run>/run_config.json` with `model`, `role_models`
(the overrides) and `allow_web`, and SHALL print the sum of `total_cost_usd` over the
`cost.json` files of `<run>/_work/*` (missing or null values counted as 0).

#### Scenario: Cost summary
- **WHEN** two fixtures' `cost.json` hold `total_cost_usd` 0.5 and 0.25
- **THEN** the printed total is 0.75

### Requirement: Runner reports an output-token stop with its source

When a fixture's `claude -p` result envelope shows that the run ended because it ran out
of output tokens, the runner SHALL print an error that names the fixture, states that the
output token limit was reached (so any script it wrote may be truncated), and names the
envelope field and value that signalled it. The runner SHALL NOT treat this as a usage
limit: it SHALL continue with the next fixture.

#### Scenario: Envelope signals output-token exhaustion
- **WHEN** a fixture's envelope carries the output-token-limit signal
- **THEN** stderr names the fixture, says the output token limit was reached, and quotes the signalling field and value
- **AND** the runner proceeds to the next fixture

#### Scenario: Ordinary error is unchanged
- **WHEN** the envelope has `is_error` true for another reason, or a usage-limit message
- **THEN** the existing error and usage-limit handling applies and no output-token message is printed

#### Scenario: Clean run
- **WHEN** the envelope carries no output-token-limit signal
- **THEN** no output-token message is printed
