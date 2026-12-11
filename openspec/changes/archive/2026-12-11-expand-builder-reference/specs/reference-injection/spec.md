# Spec Delta

## ADDED Requirements

### Requirement: Anti-Patterns documents silent-failure construction cases
`reference/CadQuery Anti-Patterns.md` SHALL carry, in an `always`-tagged section, one entry per silent-failure case that leaves a valid but wrong solid: a boolean that drops geometry, edges selected before an earlier operation, an unassigned operation result, and a union that yields several solids. Each entry SHALL show bad and good code.

#### Scenario: Entries present and tagged
- **WHEN** a part with `blocks_needed: []` is rendered for a cold context
- **THEN** the rendered prompt contains all four silent-failure entries

#### Scenario: Entry shows both forms
- **WHEN** a silent-failure entry is read
- **THEN** it contains a wrong snippet and a corrected snippet

### Requirement: Silent-failure entries name the checks that catch them
Each silent-failure entry SHALL state the check that detects the case: the `cq_verify` helper where one exists, otherwise an inline assertion (volume bounds around a cut or join; `len(result.solids().vals())` for a union).

#### Scenario: Volume bound around a cut
- **WHEN** the dropped-geometry entry is read
- **THEN** it tells the author to assert volume bounds around each cut and join

#### Scenario: Solid count after a union
- **WHEN** the disjoint-union entry is read
- **THEN** it tells the author to assert the solid count of the result

### Requirement: FDM guide defers fit numbers to the profile
`reference/FDM 3D Print Design Guidelines.md` SHALL NOT carry a fit-clearance table. Its "Baseline & Tolerances" section SHALL direct the reader to the profile's `fit_clearance_mm` (or the plan's `clearance_mm`) for press, snug, snap, sliding and loose values.

#### Scenario: No duplicate table
- **WHEN** the FDM guide is read
- **THEN** it contains no per-fit clearance range table

#### Scenario: Pointer present
- **WHEN** a planning prompt or cold-context part prompt is rendered
- **THEN** the baseline section names `fit_clearance_mm` as the source of fit values

### Requirement: FDM guide states horizontal-hole sizing compensation
The "Holes & Openings" section SHALL state that a horizontal hole prints undersized and names the profile's `horizontal_hole_allowance_mm` (default stated in the text) as the diameter allowance to add, and SHALL distinguish it from the roof-shape rule (teardrop peak or flat roof above the circle).

#### Scenario: Horizontal-hole bullet present
- **WHEN** a part with `blocks_needed: ["teardrop_bore"]` is rendered for a cold context
- **THEN** the "Holes & Openings" text names the horizontal-hole diameter allowance and the profile key
