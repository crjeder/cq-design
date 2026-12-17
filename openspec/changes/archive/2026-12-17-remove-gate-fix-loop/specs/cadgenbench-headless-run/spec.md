# Spec Delta

## MODIFIED Requirements

### Requirement: Group shorthands set several roles at once

The runner SHALL accept `--planner-model`, `--coder-model`, `--validator-model` and
`--research-model`. Each SHALL set `models[ROLE]` for its roles: planner -> `planner`;
coder -> `part_author`; validator -> `auditor`, `oracle`; research ->
`sourcing`, `research`. Groups SHALL be applied before `--role-model`, so an explicit
`--role-model` for a role overrides its group.

#### Scenario: Four groups
- **WHEN** the runner is given `--planner-model A --coder-model B --validator-model C
  --research-model D`
- **THEN** the work-dir config has `planner` A; `part_author` B; `auditor`
  and `oracle` C; `sourcing` and `research` D

#### Scenario: Explicit role beats group
- **WHEN** given `--coder-model B --role-model part_author=inline`
- **THEN** `part_author` is `inline`
