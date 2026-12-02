## MODIFIED Requirements

### Requirement: Boundary conditions resolve from named interfaces

The load's `applied_at` SHALL name one `interfaces[].name` on the part and `grounded_at`
SHALL name one or more. Each named interface SHALL resolve to a surface patch on the
meshed part's outer boundary, located by its `position_mm` and `axis` and sized by its
`diameter_mm` or `size_mm`. Mesh nodes SHALL never be selected by distance from
`position_mm` alone, and interior or cavity-surface nodes SHALL never be part of a patch.

- An interface with `diameter_mm` SHALL resolve to a **fastener patch**: the boundary
  triangles forming the bore wall around the line through `position_mm` along `axis`,
  at radius `diameter_mm/2` within a tolerance smaller than the shell wall thickness.
- An interface with `size_mm` SHALL resolve to a **contact patch**: the outermost
  boundary triangles whose outward normal matches `axis`, inside the `[w, h]` rectangle
  centred on `position_mm` and within `max(w, h)` of it along `axis`.

The nodes of an `applied_at` patch form the loaded set; the nodes of every `grounded_at`
patch form the fully fixed set. The load SHALL be applied as `magnitude_n` distributed
over the loaded patch in proportion to patch area, in the direction of the part's
`load.dir`, or of `load.applied_dir` when that per-interface override is declared.
`grounded_at` interfaces take no direction: they are fully fixed.

The result SHALL echo, for each resolved set, the interface name, the patch kind
(`fastener` or `contact`), the node count, the patch area, the coverage, and the patch
centroid, so the author can see what was actually fixed and loaded.

#### Scenario: Fastener interface resolves to the bore wall
- **WHEN** `grounded_at: ["wall_screws"]` names an interface with `position_mm` at the
  centre of a through bore, `diameter_mm` equal to the bore, and `axis` along the bore
- **THEN** the fixed set is the bore wall's surface nodes along the bore's length, no
  node off the bore wall is fixed, and the result reports kind `fastener`, node count,
  area, and a centroid on the bore axis

#### Scenario: Contact interface resolves to the outermost matching face
- **WHEN** `applied_at` names an interface with `size_mm` `[w, h]`, `axis` equal to the
  outward normal of a flat face, and `position_mm` at the pad's centre below that face
- **THEN** the loaded set is that face's surface nodes inside the `[w, h]` rectangle,
  excluding the cavity-side surface one wall thickness inward, and the result reports
  kind `contact` with its area and coverage

#### Scenario: Load magnitude is distributed by area, not applied at a point
- **WHEN** a load of `magnitude_n` is applied at a patch with a non-uniform mesh
- **THEN** the nodal forces sum to `magnitude_n` in the `load.dir` direction, and each
  node's share is proportional to the patch area attached to it

#### Scenario: Per-interface direction override
- **WHEN** the part declares `load.applied_dir` differing from `load.dir`
- **THEN** the traction is applied along `applied_dir`, and the result echoes which
  direction was used so the applied direction is never ambiguous

### Requirement: Missing inputs and missing dependencies degrade to a stated skip

When the part declares no `magnitude_n`, no `applied_at`, or no `grounded_at`; when a named
interface does not exist or carries no `position_mm`, no `axis`, or neither `diameter_mm`
nor `size_mm`; when a named interface's patch is empty, a patch covers less than half its
declared area (`w * h` for a contact patch, the full bore wall over the patch's axial
length for a fastener patch), or a fastener patch's centroid lies more than a quarter of
the bore radius off its axis; when meshing fails; when the hollow-shell volume cannot be
constructed (for example, a local feature thinner than the shell thickness produces a
self-intersecting or degenerate offset); or when the optional `fem` dependency group is
not installed, `fem_check.py` SHALL emit `status: "skipped"` with a `reason` naming which
input, anchor, or dependency was missing or mismatched, and SHALL exit 0. A mismatched
anchor SHALL never be solved on a substitute region.

The `gmsh` and `scikit-fem` dependencies SHALL live in an optional `fem` dependency group,
not in the default install, so the default `uv sync` and every existing check remain
pip-only and unchanged in size.

#### Scenario: Part declares no load magnitude
- **WHEN** a part's `load` carries `dir` and `type` but no `magnitude_n`
- **THEN** the result is `status: "skipped"` with a reason naming the missing magnitude,
  exit 0, and no solve is attempted

#### Scenario: Anchor names an interface without a position
- **WHEN** `grounded_at` names an interface that exists but carries no `position_mm`
- **THEN** the result is `status: "skipped"` naming that interface, and no footprint is
  guessed for it

#### Scenario: Anchor names an interface without an axis
- **WHEN** `applied_at` names an interface with `position_mm` and `size_mm` but no `axis`
- **THEN** the result is `status: "skipped"` naming that interface and `axis`, and no
  patch orientation is estimated from the geometry

#### Scenario: Mis-declared anchor finds no surface
- **WHEN** a `grounded_at` interface's `position_mm` and `axis` meet no boundary triangle
  of the part
- **THEN** the result is `status: "skipped"` naming the anchor, and no solve is attempted

#### Scenario: Contact patch covers too little of its footprint
- **WHEN** an `applied_at` contact patch's area is under half of its declared `w * h`
- **THEN** the result is `status: "skipped"` naming the anchor and the measured coverage

#### Scenario: Fastener patch does not surround its axis
- **WHEN** a fastener interface's axis line runs along the edge of a bore so the matched
  wall covers only one side
- **THEN** the result is `status: "skipped"` naming the anchor, because the patch covers
  under half of a full bore wall or its centroid lies more than a quarter radius off the
  axis

#### Scenario: FEM dependencies not installed
- **WHEN** `fem_check.py` runs in an environment synced without the `fem` group
- **THEN** it emits `status: "skipped"` reporting the missing dependencies, exits 0, and
  the pipeline proceeds exactly as it does without this capability

#### Scenario: Meshing fails
- **WHEN** gmsh cannot mesh the part's STEP geometry
- **THEN** the result is `status: "skipped"` carrying the mesher's error as the reason, and
  the pipeline is not interrupted

#### Scenario: Shell construction fails on a thin local feature
- **WHEN** a part has a local feature thinner than twice the profile's `wall_min_mm`, and
  building the hollow-shell volume produces self-intersecting or degenerate geometry
- **THEN** the result is `status: "skipped"` carrying the shell-construction failure as the
  reason, and the pipeline is not interrupted
