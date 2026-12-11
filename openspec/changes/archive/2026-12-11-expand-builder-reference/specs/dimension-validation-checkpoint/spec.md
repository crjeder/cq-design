# Spec Delta

## ADDED Requirements

### Requirement: Phase 1 states a tolerance margin by dimension source
`skill/phase1_requirements.md` SHALL give a tolerance margin for a dimension according to its source: 0.5 mm for hand-measured, 0.2 mm for a datasheet value, 2 mm for a guess, and SHALL relate each to the `parameters.py` origin tags (`# user`, `# researched`, `# assumed`).

#### Scenario: Table present with three sources
- **WHEN** `skill/phase1_requirements.md` is read
- **THEN** it lists hand-measured, datasheet and guess with their margins

#### Scenario: Guess is named as an assumption
- **WHEN** a dimension is a guess
- **THEN** the guidance directs that it be named as an assumption in the reformulation, consistent with the existing assume rule
