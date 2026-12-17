# Spec Delta

## MODIFIED Requirements

### Requirement: A working-directory config names the model for each LLM role

A `skill_config.json` file in the working directory SHALL carry a `models` object with
the keys `planner`, `part_author`, `sourcing`, `research`, `auditor`, and
`oracle`. Each value SHALL be either a model id or the literal `"inline"`. A model id is
passed to `claude -p --model` verbatim. `"inline"` means the role runs in the calling
session, with no spawn and no `--model` flag. When a key is absent, the role SHALL use the
value in the shipped `src/skill_config.default.json`. A key that names no role (for example
a leftover `fix_loop`) SHALL be ignored. The agent file's `model:` SHALL NOT
be relied on, because hosts may ignore it.

#### Scenario: Role model is read from the config

- **WHEN** the pipeline is about to dispatch a role and `skill_config.json` exists with
  a value for that role
- **THEN** that value is used as the model for the dispatch, with no skill-file edit
  required to change it

#### Scenario: Inline value suppresses the spawn override

- **WHEN** a role's configured value is `"inline"`
- **THEN** the role runs in the calling session and no `--model` flag or model override
  is passed

#### Scenario: Absent key falls back to the shipped default

- **WHEN** `skill_config.json` has no `auditor` key
- **THEN** the render output's `model` is `models.auditor` from
  `src/skill_config.default.json`

#### Scenario: Recorded model is the real one

- **WHEN** a builder attempt is logged
- **THEN** the `model` field holds the id the builder actually ran on, not a stale default

#### Scenario: Oracle default

- **WHEN** `render_prompt.py oracle` runs with no `skill_config.json`
- **THEN** the output's `model` is `models.oracle` from `src/skill_config.default.json`,
  a Sonnet id, and `agent_model` is `sonnet`

#### Scenario: Leftover fix_loop key is ignored

- **WHEN** `skill_config.json` still carries `models.fix_loop`
- **THEN** no role reads it and no error is raised

### Requirement: A missing config falls back, it does not fail

A missing `skill_config.json`, a missing `models` object, or a missing role key SHALL
NOT abort the pipeline or the quality gate. Each affected role SHALL fall back to its
documented default: strongest available for `planner` and mid-tier for `part_author`.

#### Scenario: Pipeline runs in an unseeded directory

- **WHEN** Phase 2 or Phase 3 runs and no `skill_config.json` exists
- **THEN** the phase dispatches its agent on the documented fallback tier rather than
  reporting a configuration error

#### Scenario: Gate fix loop without a config

- **WHEN** `quality_gate.py` runs and no `skill_config.json` exists
- **THEN** the gate runs and reports normally; it has no fix loop and reads no model config
