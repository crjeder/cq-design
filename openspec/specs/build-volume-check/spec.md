# build-volume-check Specification

## Purpose

Fail the quality gate when the print-pose part cannot fit the printer profile's build volume.

## Requirements

### Requirement: Gate reads the printer build volume
`quality_gate` SHALL read `build_volume_mm` from the `profile.json` beside the plan. When the file or the field is absent, the build-volume check SHALL be skipped without emitting a finding.

#### Scenario: No profile
- **WHEN** no `profile.json` exists beside the plan
- **THEN** no `build_volume_exceeded` finding is emitted and the gate output is otherwise unchanged

### Requirement: Posed part must fit the bed
`quality_gate._analyze_stl` SHALL emit a `build_volume_exceeded` issue with `severity: "error"` when the print-pose part cannot fit `build_volume_mm`, comparing the Z extent to `z` and the XY footprint to `x` by `y` allowing any rotation about Z. The issue SHALL carry the part extents, the bed size, the exceeded axis and the print-pose location of the extreme point. The type SHALL be in `PRINT_ONLY_TYPES`.

#### Scenario: Taller than the Z limit
- **WHEN** the posed part is 300 mm tall and `build_volume_mm.z` is 250
- **THEN** a `build_volume_exceeded` error names axis `z`, extent 300 and limit 250

#### Scenario: Fits only when yawed
- **WHEN** the footprint is a 250 x 20 mm bar on a 200 x 200 mm bed whose diagonal admits it
- **THEN** no finding is emitted

#### Scenario: Fits
- **WHEN** the posed bounding box is inside the volume
- **THEN** no `build_volume_exceeded` finding is emitted

#### Scenario: CAD intent
- **WHEN** the plan's `design_intent` is `"cad"`
- **THEN** the finding is dropped from the report
