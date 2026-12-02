# FEM Stress Advisor

## Purpose

Defines `src/fem_check.py`, an advisory linear-static FEM solver that evaluates a part's
declared load case on its exported STEP geometry and reports a per-candidate-orientation
failure index, a stress-concentration signal, and a geometry hint -- never blocking the
pipeline. It never infers boundary conditions from geometry; it resolves them only from
the plan's named interfaces, shares its candidate-orientation enumeration with
`src/print_orientation.py`, and reads material allowables from the single source in
`src/material_properties.json`.

## Requirements

### Requirement: A FEM advisor solves a declared load case on the part's STEP geometry

The system SHALL provide `src/fem_check.py`, which builds a hollow-shell volume from a
part's exported STEP geometry, tet-meshes that shell, solves one linear-static isotropic
load case, and emits a JSON result to stdout. The script SHALL take the part's STEP file,
`BUILD_PLAN.json`, and the part id, and SHALL derive every boundary condition from the
part's declared `load` -- never from the bounding box, the geometry, or any other
inference.

The hollow-shell volume SHALL be built with one uniform wall thickness applied to every
face of the part alike -- vertical and horizontal faces are not distinguished -- sourced
from the plan's printer profile `constraints.wall_min_mm`, so the solve reflects only the
material the slicer will actually lay down solid (the shell), never the sparse infill
interior.

The result SHALL always carry `status` (`"ok"` or `"skipped"`), and on `"ok"` SHALL
carry the per-orientation failure-index table, the peak location, the concentration
ratio, the geometry hint, the resolved boundary conditions, and the resolved shell
thickness described in the requirements below.

#### Scenario: A part with a complete load case is solved
- **WHEN** `fem_check.py` runs on a part whose `load` declares `magnitude_n`,
  `applied_at`, and `grounded_at`, and whose named interfaces carry `position_mm`
- **THEN** the result has `status: "ok"` and carries a failure index for every candidate
  orientation, the peak stress location, and a geometry hint

#### Scenario: Boundary conditions are never inferred from geometry
- **WHEN** any part is analysed
- **THEN** the fixed and loaded node sets are resolved only from the interfaces named by
  `grounded_at` and `applied_at`, and no bounding-box face, largest face, or other
  geometric heuristic contributes to either set

#### Scenario: Only the wall-thickness shell is meshed
- **WHEN** `fem_check.py` solves a part
- **THEN** the solved volume is a hollow shell of the profile's `constraints.wall_min_mm`
  thickness, not the part's full solid volume, and the result states the thickness used

#### Scenario: Shell thickness is uniform across the part
- **WHEN** a part has both near-vertical and near-horizontal faces
- **THEN** both get the same shell thickness -- `constraints.wall_min_mm` -- with no
  face-normal-dependent split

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


### Requirement: Mesh size is chosen by the author and the result is re-runnable

`fem_check.py` SHALL take the mesh size as a required `--mesh-size <mm>` argument rather
than deriving a default. The result SHALL echo the mesh size together with the resulting
node and element counts, so the author can judge whether the discretisation supports the
number reported.

`skill/phase3_build.md` SHALL instruct the author that an implausible
result -- an extreme concentration ratio, a failure index far from what the geometry
suggests, or a peak at an unexpected location -- is grounds to re-run at a smaller mesh
size and compare: a `fi_p99` that moves substantially between the two runs means the
coarser mesh was not converged and its number SHALL NOT be cited; a `fi_p99` that holds
means the result is mesh-independent at that size.

#### Scenario: Mesh size must be stated
- **WHEN** `fem_check.py` is invoked without `--mesh-size`
- **THEN** it reports the missing argument rather than choosing a size on the author's
  behalf

#### Scenario: Result carries its discretisation
- **WHEN** a solve completes
- **THEN** the result states the mesh size used and the resulting node and element counts

#### Scenario: Implausible result is re-run finer
- **WHEN** a result's concentration ratio or failure index does not match what the geometry
  suggests
- **THEN** the author re-runs at a smaller mesh size and compares `fi_p99` between the two
  runs before citing either number

### Requirement: The failure criterion is anisotropic and evaluated per candidate orientation

The system SHALL solve once, isotropically, in the part's build pose, and SHALL then
evaluate the failure index for each candidate print orientation by rotating the solved
stress tensor into that candidate's print pose. The candidate set SHALL be the one
enumerated by `src/print_orientation.py`, imported rather than re-derived, so both tools
index the identical list.

For each candidate, with `z` the candidate's build direction, the failure index SHALL be

```
FI = max( sigma_zz / S_z, tau_z / S_shear, vm_inplane / S_inplane )
```

where `S_z`, `S_shear`, and `S_inplane` are the interlayer tensile, interlayer shear, and
in-plane tensile allowables for the plan's material. The system SHALL NOT compare a von
Mises equivalent stress against an interlayer allowable.

The result SHALL state, as an explicit field, that the solve was isotropic and that the
material anisotropy enters at the criterion, so no consumer reads the failure index as a
certified value.

#### Scenario: Interlayer tension dominates an across-layer load
- **WHEN** a candidate orientation places the load direction along build Z
- **THEN** that candidate's failure index is driven by the `sigma_zz / S_z` term and is
  higher than a candidate placing the same load in the layer plane

#### Scenario: One solve serves every candidate
- **WHEN** N candidate orientations are evaluated
- **THEN** exactly one linear-static solve is performed, and the N failure indices are
  computed by rotating that solve's stress tensor

#### Scenario: Candidate sets cannot drift apart
- **WHEN** the candidate enumeration in `print_orientation.py` changes
- **THEN** the failure-index table changes with it, because `fem_check.py` imports that
  enumeration rather than carrying its own

### Requirement: The concentration ratio distinguishes a sharp corner from a thin section

The result SHALL carry both `fi_max` and `fi_p99` (the 99th-percentile nodal failure
index) and their ratio. A ratio above the concentration threshold SHALL be reported as a
stress concentration -- the peak is confined to a small neighbourhood, characteristic of a
sharp re-entrant corner rather than an overstressed section -- and the geometry hint SHALL
recommend filleting the concave edge or chamfering the bearing face so the load
distributes. A ratio at or below the threshold SHALL be reported as a distributed stress
and the hint SHALL recommend thickening the section or comparing the candidate table for a
better orientation.

Any per-orientation strength value consumed downstream SHALL be derived from `fi_p99`,
which is mesh-insensitive, not from `fi_max`.

#### Scenario: Unfilleted internal corner
- **WHEN** the peak failure index is confined to nodes around a sharp concave edge, giving
  a high `fi_max / fi_p99` ratio
- **THEN** the result reports a stress concentration and the hint recommends a fillet or a
  load-distributing chamfer, not a thicker section

#### Scenario: Genuinely undersized web
- **WHEN** the elevated failure index is spread across a real volume, giving a low ratio
- **THEN** the result reports a distributed stress and the hint recommends thickening the
  section or re-orienting

#### Scenario: Mesh refinement does not move the reported strength
- **WHEN** the same part is analysed at two mesh sizes
- **THEN** `fi_max` may differ substantially at a sharp corner while the value consumed
  downstream, `fi_p99`, stays comparable

### Requirement: The advisor never blocks

`fem_check.py` SHALL exit 0 on any failure index, however high. It SHALL NOT be added as a
`src/quality_gate.py` stage, and no phase SHALL block on its result. The result SHALL reach
the part author in the Phase 3 loop and the user at the relevant checkpoint; the decision
to act on it belongs to the author.

#### Scenario: Failure index above the allowable
- **WHEN** a solve reports a failure index greater than 1.0
- **THEN** `fem_check.py` exits 0, the quality gate is unaffected, and the number and hint
  are surfaced to the part author

#### Scenario: No gate stage is added
- **WHEN** `quality_gate.py` runs
- **THEN** it performs no FEM analysis and its set of stages is unchanged by this
  capability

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


### Requirement: Material allowables have one machine-readable source

The elastic constants and the three allowables per material SHALL live in
`src/material_properties.json`, which `fem_check.py` reads. The Material Constants table in
`reference/Engineering Design Rules.md` SHALL be derived from that file rather than
maintained independently, and a test SHALL assert the two agree.

#### Scenario: Table and solver cannot disagree
- **WHEN** a material's interlayer allowable is changed
- **THEN** it is changed in `src/material_properties.json`, the injected reference table
  reflects the same value, and the test asserting their agreement passes

#### Scenario: Material not in the table
- **WHEN** the plan declares a material with no entry in `src/material_properties.json`
- **THEN** the result is `status: "skipped"` naming the material, rather than substituting
  another material's constants

### Requirement: A thickness-mismatch warning flags a questionable uniform-thickness assumption

The result SHALL carry a `thickness_mismatch_warning` field whenever the profile's wall
thickness (`constraints.wall_min_mm`) and its top/bottom shell thickness
(`constraints.top_bottom_layers` times the layer height) differ by more than 25%, computed
as `abs(wall - topbot) / max(wall, topbot)`. The field SHALL state both thickness values and
the percent difference. When the two are within 25% of each other, the field SHALL be
absent. Emitting this warning SHALL NOT change `status` or cause the advisor to skip or
block -- it is additional information within the same never-blocking result.

#### Scenario: Divergent thickness triggers a warning
- **WHEN** a profile's wall thickness and top/bottom shell thickness differ by more than
  25%
- **THEN** the result carries `thickness_mismatch_warning` stating both values and the
  percent difference, and `status` is unaffected

#### Scenario: Matching thickness emits no warning
- **WHEN** a profile's wall thickness and top/bottom shell thickness differ by 25% or less
- **THEN** the result carries no `thickness_mismatch_warning` field
