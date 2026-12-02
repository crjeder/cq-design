# Required Wall Thickness

## Purpose

Defines the opt-in `--required-thickness` mode of `src/fem_check.py`: a search for the
smallest uniform hull thickness, in whole wall loops, at which a part's declared load case
passes. The part is treated as an empty hull (infill carries no load); the result is one
global value, never regional, and the mode never blocks the pipeline.

## Requirements

### Requirement: The advisor can search for the required uniform hull thickness

`fem_check.py` SHALL accept an opt-in `--required-thickness` flag. With it, the advisor SHALL
treat the part as an empty hull (wall material only, infill carrying no load, as in the
default solve) and SHALL search for the smallest uniform shell thickness `t_req`, a whole number of wall loops (`loops * line_width`), at which the
part's declared load case passes, by re-meshing and re-solving the hull at trial
thicknesses. Every boundary condition SHALL still come from the part's declared `load` and
named interfaces; the search SHALL NOT alter them.

The pass criterion SHALL be `fi_p99 <= 1 / safety_factor`, where `fi_p99` is the lowest
`fi_p99` across the candidate print orientations enumerated by `src/print_orientation.py`,
and `safety_factor` is `--safety-factor` when given, else `default_safety_factor` from
`src/material_properties.json`. Without the flag, behaviour SHALL be unchanged.

#### Scenario: Search finds a thickness that passes
- **WHEN** `fem_check.py --required-thickness` runs on a part that fails at the declared
  `wall_min_mm` but passes at some larger thickness below the solid limit
- **THEN** the result carries `required_thickness.t_req_mm` at which the criterion holds, and
  every trial in `required_thickness.solves` below it fails the criterion

#### Scenario: Default mode is unchanged
- **WHEN** `fem_check.py` runs without `--required-thickness`
- **THEN** the result carries no `required_thickness` block and performs exactly one solve

### Requirement: The search is bounded by the printer floor and the solid limit

The slicer lays walls in whole loops, so trial thicknesses SHALL be `loops * line_width`,
with `line_width` from `profile.json` `motion.line_width_mm`, else the nozzle diameter. The
search interval SHALL run from `ceil(constraints.wall_min_mm / line_width)` loops (so
`t_req_mm` is never below the declared minimum) to the largest loop count whose thickness
is strictly under half the part's smallest bounding-box extent (thicker would close the
cavity). The search SHALL use at most 8 solves and SHALL report every solve it ran.

#### Scenario: Floor governs
- **WHEN** the part passes at the floor loop count
- **THEN** `required_thickness.verdict` is `floor_governs`, `t_req_mm` is the floor loop
  count times `line_width`, and only that one solve is run

#### Scenario: Even a solid part fails
- **WHEN** the part fails at the largest loop count that still leaves a cavity
- **THEN** `required_thickness.verdict` is `solid_insufficient`, `t_req_mm` is `null`, and the
  hint states that the load case is not met by wall thickness alone (change geometry, load
  path or material)

#### Scenario: Result is a whole number of loops
- **WHEN** a thicker hull is required
- **THEN** `required_thickness.wall_loops` is an integer, `t_req_mm` equals
  `wall_loops * line_width_mm`, and the trial one loop thinner failed

#### Scenario: Solve budget exhausted
- **WHEN** the passing and failing loop counts are not adjacent after 8 solves
- **THEN** the result reports the smallest passing trial as `t_req_mm` with
  `required_thickness.converged` false

### Requirement: The required-thickness result states its assumptions and never blocks

The `required_thickness` block SHALL carry `t_req_mm`, `wall_loops`, `line_width_mm`, `verdict` (`thicken`, `floor_governs`,
or `solid_insufficient`), `declared_wall_min_mm`, `safety_factor`, `governing_candidate`
(index and normal of the orientation that set the pass), `solves` (one entry per trial:
`thickness_mm`, `fi_p99`, `passes`), `converged`, and an `assumptions` string stating that
infill is ignored, thickness is uniform on every face, and the solve is isotropic with
anisotropy only in the criterion. A meshing or solve failure at a trial thickness SHALL
degrade to `status: "skipped"` naming the thickness, exactly as in the default mode. The
mode SHALL always exit 0 and SHALL NOT be a quality-gate stage.

Regional (per-face or per-feature) thickness SHALL NOT be reported; the result SHALL state
that `t_req_mm` is a single global value.

#### Scenario: Verdict thicken carries both numbers
- **WHEN** the part fails at `wall_min_mm` and a larger thickness passes
- **THEN** the verdict is `thicken` and the result states both `declared_wall_min_mm` and
  `t_req_mm`

#### Scenario: Meshing fails at a trial thickness
- **WHEN** gmsh fails to build the hull at a trial thickness
- **THEN** the result is `status: "skipped"` with a reason naming that thickness, and the
  exit code is 0
