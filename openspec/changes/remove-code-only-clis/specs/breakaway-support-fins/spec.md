## MODIFIED Requirements

### Requirement: Placement script suggests fins from overhang regions
`fin_placement.suggest_fins` SHALL take a print-pose mesh and return a list of fins, each
holding `anchor_xyz_mm`, `height_mm`, `length_mm` and `region_area_mm2`, one per overhang
region exceeding the plan overhang limit. It SHALL reuse `mesh_io` overhang classification,
skip regions reported as bridges, and SHALL NOT modify any geometry or write any file. The
module SHALL have no command-line entry point; `quality_gate.py` is its caller.

#### Scenario: Overhang gets a suggestion
- **WHEN** the mesh has a 60 degree overhang region and the limit is 45 degrees
- **THEN** the returned list contains one entry whose anchor lies on that region

#### Scenario: Self-supporting part
- **WHEN** no downward face exceeds the limit
- **THEN** the returned list is empty

#### Scenario: Bridge skipped
- **WHEN** an overhang region is a bridge under `bridge_max_mm`
- **THEN** no fin is suggested for it
