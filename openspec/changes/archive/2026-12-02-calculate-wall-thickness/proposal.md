## Why

`fem_check.py` reports a failure index for the wall thickness the profile happens to declare (`constraints.wall_min_mm`), but never answers the question the author actually has: how thick must the wall be for this load case? Issue #385 asks for that number, global first, regional later. Since the solve already models the part as an empty hull (shell only, infill ignored), the required thickness can be searched on that same hull model.

## What Changes

- `fem_check.py` gains an opt-in `--required-thickness` mode that finds the smallest uniform shell thickness at which the part passes under its declared load case, by re-meshing and re-solving the hull at several thicknesses.
- Pass criterion: `fi_p99 <= 1 / safety_factor` for the best candidate print orientation, with the safety factor from `material_properties.json` (`default_safety_factor`) unless `--safety-factor` overrides it.
- The result gains a `required_thickness` block: required thickness, the bracketing solves (thickness vs `fi_p99`), the candidate orientation that governed, the declared `wall_min_mm`, and a verdict (`ok`, `thicken`, `floor_governs`, `solid_insufficient`).
- The infill is treated as carrying no load (empty hull); the result states this assumption.
- Regional thickness (step 2 of the issue) is out of scope; the design records why and what the open question (slicer vs model) is.
- Never blocking: the mode keeps the advisor's skip-on-missing-input and exit-0 behaviour.

## Capabilities

### New Capabilities
- `required-wall-thickness`: search for the smallest uniform hull thickness that satisfies the declared load case, its pass criterion, bounds, result shape, and verdicts.

### Modified Capabilities
<!-- none: the default-mode requirements of `fem-stress-advisor` are unchanged; the shell thickness only becomes a parameter internally -->


## Impact

- Code: `src/fem_check.py` (thickness parameter threaded through `mesh_step`/`run_fem_check`, new search function, CLI flags), tests in `tests/` for the search (bracketing, floor, solid-insufficient).
- Docs: `reference/scripts.md` `fem_check.py` row, `documentation/todo-simulation.md` item removed, `skill/phase3_build.md` if it cites FEM advisor usage.
- Cost: each search runs 3 to 6 mesh+solve cycles, so the mode is opt-in.
- No new dependencies (uses the existing optional `fem` group).
