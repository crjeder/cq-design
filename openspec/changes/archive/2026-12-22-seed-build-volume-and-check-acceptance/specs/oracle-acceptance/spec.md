# Spec Delta

## ADDED Requirements

### Requirement: A binding can declare the sections of one object
An `acceptance_bindings` entry for an `extent` or `part_count` statement SHALL accept an
optional `sections` list of further part ids that form one object with `part`. Validation
SHALL reject an unknown id, `sections` on any other statement kind, and a part listed as a
section of two different objects or both as a `part` with sections and as a section.

#### Scenario: Unknown section
- **WHEN** a binding lists a section id that is no part of the plan
- **THEN** `plan.py validate` fails naming the statement and the id

#### Scenario: Wrong statement kind
- **WHEN** a `feature` binding has `sections`
- **THEN** validation fails naming the statement

### Requirement: A sectioned object is counted once
`part_count` SHALL compare `n` with the number of plan parts minus the parts listed in any
binding's `sections`.

#### Scenario: One shelf in two sections
- **WHEN** `S1` expects 1 part and the plan has `shelf_a` and `shelf_b`, with `shelf_b` in
  `sections` of a binding on `shelf_a`
- **THEN** validation reports no part-count error

#### Scenario: Undeclared split
- **WHEN** the same plan has no `sections`
- **THEN** validation fails with expected 1, found 2

### Requirement: A sectioned extent is measured on the assembly
For an `extent` binding with `sections`, the gate SHALL check the bound against the combined
bounding box of the assembled-pose STLs of `part` and its sections, and SHALL report
`oracle_unmet` when any member part is gated. Plan validation SHALL NOT compare that binding
with any single part's `dimensions`.

#### Scenario: Assembled length met
- **WHEN** `S2` asks for a largest extent of at least 600 mm and two 300 mm sections are
  posed end to end
- **THEN** no oracle issue is emitted

#### Scenario: Assembled length short
- **WHEN** the posed sections span 560 mm
- **THEN** the gate emits `oracle_unmet` for `S2` with both values

#### Scenario: Missing section STL
- **WHEN** a member's assembled STL does not exist
- **THEN** the gate emits an error for `S2` naming the union, not a pass

## MODIFIED Requirements

### Requirement: Built geometry is verified against bound statements

The quality gate SHALL run an `oracle` stage when `acceptance.json` exists. For each
bound, non-`visual` statement on the gated part, `oracle.verify` SHALL check: for
`feature`, `fit`, and `spacing`, that the bound interfaces have no feature-presence
failure; for `extent` without `sections`, the sorted extents of the part's BRep bounding
box in build pose against the bound (with `sections`, the assembled measurement applies
instead); for `probe`, each bound probe evaluated on the final body with `probes.py`. Each
unmet statement SHALL produce an issue `{"source": "oracle", "severity": "error", "type":
"oracle_unmet", "statement": <id>, "message", "hint", "round"}`.

#### Scenario: Extent exceeded

- **WHEN** `S2` says the largest extent is at most 120 mm and the built part's largest
  bbox extent is 131 mm
- **THEN** the gate emits `oracle_unmet` for `S2` with both values in the message

#### Scenario: Probe statement met

- **WHEN** `S6` is bound to a probe `S6: lip blocks lift-out` that passes on the final body
- **THEN** no oracle issue is emitted for `S6`
