## ADDED Requirements

### Requirement: Fix-round resumes carry earlier rounds' history

Each builder resume for a `fix` finding after the first round SHALL list, for every earlier
round on that part, the finding types addressed and the round's `delta` outcome
(`resolved`, `regressed`, reverted or kept), and SHALL instruct the builder to change only
the failing construct. The history SHALL be built from the saved per-round gate reports and
SHALL NOT require a new script or a gate report schema change.

#### Scenario: Round 2 knows round 1 failed
- **WHEN** round 1 left `delta.resolved` empty and was reverted, and round 2 resumes the builder
- **THEN** the resume names round 1's finding types, states it resolved nothing and was reverted, and tells the builder to change only the failing construct

#### Scenario: First round has no history
- **WHEN** the first `fix` round resumes the builder
- **THEN** no previous-attempts block is included
