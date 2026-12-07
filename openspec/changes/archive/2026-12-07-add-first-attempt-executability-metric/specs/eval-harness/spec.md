## ADDED Requirements

### Requirement: First-attempt executability metric
The scorecard SHALL report, per case and aggregated, `first_attempt_executable_rate`: the
fraction of parts whose first-written `attempts.jsonl` record has `outcome` `pass`, i.e. the
script executed cleanly on its first try per the wrapper's `success` / `errors`. The metric
SHALL be computed from the raw (unfolded) records, so a later visual-review follow-up record
for the same attempt does not change it. The per-case value SHALL be null, shown `n/a` in the
markdown, when the case has no `attempts.jsonl`; the aggregate SHALL be the mean over cases
with a value.

#### Scenario: Clean first run
- **WHEN** a part's first record is `outcome: pass`
- **THEN** it counts as executable on the first attempt

#### Scenario: Wrapper failure on first run
- **WHEN** a part's first record is `outcome: fail` with a wrapper error type, and a later attempt passes
- **THEN** it does not count as executable on the first attempt

#### Scenario: Visual-review failure does not count against executability
- **WHEN** a part's attempt-1 base record is `pass` and a later `visual_mismatch` follow-up record is appended for attempt 1
- **THEN** it counts as executable on the first attempt, while `first_shot_rate` (folded) treats it as failed

#### Scenario: No telemetry
- **WHEN** a case has no `build/attempts.jsonl`
- **THEN** its `first_attempt_executable_rate` is null and shown as `n/a`
