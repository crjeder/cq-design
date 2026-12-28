# Spec Delta

## ADDED Requirements

### Requirement: An assumed dimension is reported on every run
The gate SHALL emit one `warning` finding (`source: "parameters"`, `type: "parameter_assumed"`) for each `parameters.py` constant whose origin tag is `assumed`, naming the constant, its value and the stated basis. It SHALL NOT fail the gate.

#### Scenario: Approved guess
- **WHEN** `parameters.py` has `HANDLE_DIA_MM = 24.0  # assumed: typical broom handle` and the gate runs
- **THEN** the report has a `parameter_assumed` warning naming `HANDLE_DIA_MM`, and `passed` is unchanged by it

#### Scenario: Value later measured
- **WHEN** that line becomes `HANDLE_DIA_MM = 23.6  # user: caliper`
- **THEN** no `parameter_assumed` warning is emitted for it

### Requirement: A sourced constant says how it was obtained
The gate SHALL emit a `warning` finding (`type: "parameter_source_missing"`) for a constant tagged `user` or `researched` with no `: <text>` after the tag. The mutability suffixes (`range`, `free`, `fixed`) SHALL NOT count as that text. It SHALL NOT fail the gate.

#### Scenario: Bare tag
- **WHEN** a constant ends in `# user` or `# user, fixed`
- **THEN** a `parameter_source_missing` warning names it

#### Scenario: Stated method
- **WHEN** a constant ends in `# user: caliper at grip`
- **THEN** no such warning is emitted

#### Scenario: Design choice
- **WHEN** a constant is tagged `design choice`
- **THEN** no such warning is emitted
