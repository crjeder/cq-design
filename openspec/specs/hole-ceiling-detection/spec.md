# hole-ceiling-detection Specification

## Purpose

Report the flat ceiling of a round blind hole or counterbore, an unsupported bridge inside a hole, as a gate finding.

## Requirements

### Requirement: hole ceilings are detected in print pose
`mesh_io.hole_ceilings(mesh)` SHALL find flat downward-facing regions, above the bed, that close the top of a vertical bore (a blind hole opening at the bed, or a counterbore step) with a roughly round footprint, enclosed by descending vertical walls, returning for each the bore diameter, the ceiling area and its print-pose location. It SHALL NOT require CadQuery.

#### Scenario: Blind hole drilled from below
- **WHEN** a 6 mm vertical bore ends in a flat ceiling inside the part
- **THEN** one ceiling with diameter 6 is reported at the ceiling center

#### Scenario: Through hole
- **WHEN** the bore passes through the part
- **THEN** no ceiling is reported

#### Scenario: Horizontal hole
- **WHEN** the bore axis is horizontal in print pose
- **THEN** no ceiling is reported (teardrop guidance covers it)

### Requirement: The gate reports hole ceilings
`quality_gate._analyze_stl` SHALL emit a `hole_ceiling` issue carrying `diameter_mm`, `area_mm2` and `location_xyz_mm`, with `severity: "warning"` when the diameter exceeds `bridge_max_mm` and `severity: "info"` otherwise. The hint SHALL name a teardrop/chamfered top or a sacrificial layer. The type SHALL be in `PRINT_ONLY_TYPES`.

#### Scenario: Wide blind bore
- **WHEN** a 14 mm blind bore with a flat ceiling is in the part and `bridge_max_mm` is 10
- **THEN** a `hole_ceiling` warning is emitted with diameter 14

#### Scenario: Narrow blind bore
- **WHEN** the bore diameter is 6 mm
- **THEN** a `hole_ceiling` info is emitted
