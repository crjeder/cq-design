# interface-pair-check Specification

## Purpose

Advisory plan validation that each mating-dock interface is one half of a declared pair with a fit clearance.

## Requirements

### Requirement: An unpaired dock interface is reported
In a plan with two or more parts, `plan.py validate` SHALL report each dock interface whose complement type appears on no other part. Complements: `snap_hook`/`snap_socket`, `pin`/`socket`, `mortise`/`tenon`, and `dovetail`, `finger`, `face_mount` with themselves. A part named by any `joints` member SHALL NOT be reported. A `copy_of` part SHALL be treated as also holding its source's interfaces. The finding SHALL name the part, the type and the expected complement.

#### Scenario: A hook with no socket
- **WHEN** a two-part plan declares `snap_hook` on one part, no `snap_socket` on the other, and no `joints`
- **THEN** one finding names that part, `snap_hook` and `snap_socket`

#### Scenario: Both halves on the same part only
- **WHEN** one part of a two-part plan declares both `mortise` and `tenon` and the other declares neither
- **THEN** both are reported as unpaired

#### Scenario: A mirrored copy supplies the counterpart
- **WHEN** a part declares `face_mount` and a second part is its `copy_of` with no interfaces
- **THEN** no finding is reported

#### Scenario: Single-part plan
- **WHEN** a one-part plan declares a `socket` for a bought pole
- **THEN** no finding is reported

#### Scenario: Non-dock types
- **WHEN** a part declares `screw_mount`, `snap_fit`, `pin_bore` or `clearance_opening`
- **THEN** no finding is reported for it

### Requirement: A dock pair without a clearance is reported
`plan.py validate` SHALL report a dock pair on two parts when neither interface carries `clearance_mm`. A value of 0 counts as carried. Parts named by a `joints` member SHALL NOT be reported.

#### Scenario: Pair with no clearance
- **WHEN** two parts declare `pin` and `socket` and neither has `clearance_mm`
- **THEN** one finding names both parts and `clearance_mm`

#### Scenario: One side carries it
- **WHEN** only the `socket` declares `clearance_mm: 0.25`
- **THEN** no finding is reported

#### Scenario: Joint-linked pair
- **WHEN** the two parts are members of a `joints` entry
- **THEN** no finding is reported

### Requirement: Pair findings are advisory
Pair findings SHALL be printed by `plan.py validate` after a plan passes, SHALL NOT be returned as validation errors, and SHALL NOT change the exit code.

#### Scenario: Unpaired dock in an otherwise valid plan
- **WHEN** `plan.py validate` runs on it
- **THEN** it prints the finding and exits 0
