## ADDED Requirements

### Requirement: Research and sourcing may run on a Haiku-tier model

`models.research` and `models.sourcing` SHALL accept any model id, including a Haiku-tier
id. `render_prompt.py research` and `render_prompt.py sourcing` SHALL output that id as
`model` and its alias (`haiku`) as `agent_model`. The shipped default values SHALL NOT
change.

#### Scenario: Haiku research
- **WHEN** `skill_config.json` sets `models.research` to `claude-haiku-5-5` and the
  research prompt is rendered
- **THEN** the output has `"model": "claude-haiku-5-5"` and `"agent_model": "haiku"`

#### Scenario: Haiku sourcing
- **WHEN** `models.sourcing` is `claude-haiku-5-5`
- **THEN** the sourcing output's `agent_model` is `haiku`
