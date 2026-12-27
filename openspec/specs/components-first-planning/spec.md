# components-first-planning Specification

## Purpose

Defines how planning handles a part that houses internal components, so the enclosure is derived
from what it must hold rather than sized first.

## Requirements

### Requirement: Planner works from internal components outwards

For a request with internal components (PCB, battery, connectors and the like), the planning prompt
SHALL direct the planner to list the components and their keep-out volumes first, then place
mounts/standoffs and port openings from them, and only then size the shell and lid around that
envelope.

#### Scenario: Rendered planning prompt carries the rule
- **WHEN** the planning prompt is rendered
- **THEN** it contains the components-first rule with the three steps in that order

#### Scenario: Outer size not stated
- **WHEN** a request gives a PCB, its standoff height, component height, clearances and wall
  thickness but no outer dimensions
- **THEN** the planned shell dimensions equal the values derived from those inputs

### Requirement: Keep-out volumes are checkable in the plan

The planning prompt SHALL direct the planner to record each component's keep-out volume in
`planning_notes` and to author at least one `empty_at` probe inside it on each printed part whose
material could intrude into it.

#### Scenario: Keep-out probe authored
- **WHEN** a plan houses a PCB inside a printed body
- **THEN** the body carries an `empty_at` probe inside the PCB's keep-out volume
