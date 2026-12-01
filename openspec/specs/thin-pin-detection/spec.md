# thin-pin-detection Specification

## Purpose

Report free-standing pins too thin to be more than perimeters, as an advisory gate warning.

## Requirements

### Requirement: thin pins are detected in print pose
`mesh_io.thin_pins(mesh, line_width_mm)` SHALL find connected groups of vertical faces that face outward from their axis (a post, not a hole), whose footprint short side is under twice the line width, whose long side is at most twice the short side, and whose height is at least three times the short side. It SHALL return the count, the smallest width and up to five print-pose locations, and SHALL NOT require CadQuery.

#### Scenario: Slender post on a base
- **WHEN** a 0.6 mm diameter, 8 mm tall post stands on a plate and line width is 0.45
- **THEN** one pin is reported with width 0.6 at the post

#### Scenario: Sturdy post
- **WHEN** a 3 mm diameter post of the same height stands on the plate
- **THEN** no pin is reported

#### Scenario: Thin rib or hole
- **WHEN** a thin rib (long side over twice the short side) or a thin bore is present
- **THEN** it is not reported as a pin

### Requirement: The gate reports thin pins as an advisory finding
`quality_gate._analyze_stl` SHALL emit a `thin_pin` issue with `severity: "warning"` carrying `pin_count`, `min_width_mm`, `line_width_mm` and `locations_xyz_mm` when `thin_pins` reports any. When `profile.json` supplies neither `motion.line_width_mm` nor `nozzle_mm` the check SHALL be skipped. The type SHALL be in `PRINT_ONLY_TYPES`.

#### Scenario: Thin post
- **WHEN** a part has a 0.6 mm post and the profile line width is 0.45
- **THEN** a `thin_pin` warning is emitted with the post location

#### Scenario: No profile
- **WHEN** no profile values exist
- **THEN** no `thin_pin` finding is emitted
