# small-text-detection Specification

## Purpose

Report raised or engraved text strokes narrower than the nozzle, as an advisory gate warning.

## Requirements

### Requirement: small text strokes are detected in print pose
`mesh_io.thin_strokes(mesh, nozzle_mm)` SHALL find clusters of three or more narrow raised or recessed strokes, lying within 15 mm of each other, where a stroke is a flat up-facing region (letter top or groove floor) bounded only by vertical walls at most 2 mm tall and with mean width 2*area/perimeter under the nozzle diameter, and SHALL return the cluster count, the narrowest width and up to five print-pose locations. It SHALL NOT require CadQuery and SHALL NOT interpret the characters.

#### Scenario: Embossed lettering too fine
- **WHEN** a plate carries raised strokes 0.25 mm wide, 0.4 mm tall, in a row, and the nozzle is 0.4
- **THEN** one cluster is reported with width 0.25

#### Scenario: Legible lettering
- **WHEN** the strokes are 0.8 mm wide
- **THEN** no cluster is reported

#### Scenario: Engraved lettering
- **WHEN** grooves 0.25 mm wide, 0.4 mm deep are cut into a face
- **THEN** one cluster is reported

#### Scenario: Single thin rib
- **WHEN** only one or two narrow strokes exist
- **THEN** no cluster is reported

### Requirement: The gate reports small text as an advisory finding
`quality_gate._analyze_stl` SHALL emit a `small_text` issue with `severity: "warning"` carrying `cluster_count`, `min_stroke_mm`, `nozzle_mm` and `locations_xyz_mm` when `thin_strokes` reports any cluster. When `profile.json` has no `nozzle_mm` the plan's `nozzle_mm` (default 0.4) SHALL be used. The type SHALL be in `PRINT_ONLY_TYPES`.

#### Scenario: Fine lettering
- **WHEN** a part has a cluster of 0.25 mm raised strokes and the nozzle is 0.4
- **THEN** a `small_text` warning is emitted with the cluster location and hint to enlarge the font or stroke

#### Scenario: CAD intent
- **WHEN** the plan's `design_intent` is `"cad"`
- **THEN** the finding is dropped from the report
