# floating-region-detection Specification

## Purpose

Report flat down-facing regions that would start printing on air, as an advisory gate warning.

## Requirements

### Requirement: floating regions are detected in print pose
`mesh_io.floating_regions(mesh, layer_height_mm)` SHALL find flat downward-facing regions (normal z below -0.9999) that are more than the first-layer band above the bed, have no surface beneath them within one layer, and are anchored on no side (no boundary edge whose neighbouring face descends from it), i.e. a region that starts printing on air rather than hanging off a wall or spanning a gap. It SHALL return the region count, total area and up to five print-pose locations, and SHALL NOT require CadQuery.

#### Scenario: Hovering block
- **WHEN** a separate block's underside is 10 mm above the bed and nothing lies beneath it
- **THEN** one region is reported at the block underside

#### Scenario: Shelf off a wall
- **WHEN** a slab is attached to a wall that continues below it
- **THEN** it is not reported (it is an overhang or bridge)

#### Scenario: Face resting on a lower surface
- **WHEN** an up-facing surface lies within one layer beneath the face
- **THEN** it is not reported

#### Scenario: Bed contact
- **WHEN** the downward face is within the first layer of the bed
- **THEN** it is not reported

### Requirement: The gate reports floating regions as an advisory finding
`quality_gate._analyze_stl` SHALL emit a `floating_region` issue with `severity: "warning"` carrying `region_count`, `area_mm2` and `locations_xyz_mm` when `floating_regions` reports any region. The type SHALL be in `PRINT_ONLY_TYPES`. It SHALL NOT fail the gate on its own.

#### Scenario: Floating slab
- **WHEN** a part has a slab printed on air
- **THEN** the gate emits a `floating_region` warning with the slab location

#### Scenario: Ordinary angled overhang
- **WHEN** the only unsupported surface is a 60 degree sloped face
- **THEN** `overhang_exceeded` is emitted and no `floating_region` is
