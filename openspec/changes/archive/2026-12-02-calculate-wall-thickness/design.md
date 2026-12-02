## Context

`fem_check.py` meshes the part as a hollow shell of thickness `constraints.wall_min_mm` (`mesh_step`), solves one linear-static case, and reports `fi_p99` per candidate print orientation. The shell-only model is already the "empty hull" the issue asks for: the infill is assumed to carry nothing, which is conservative. What is missing is the inverse question: given the load, what thickness is needed. Issue #385 splits it into step 1 (global) and step 2 (regional), with an open question whether regional should come from the slicer or the model.

## Goals / Non-Goals

**Goals:**
- One global number `t_req`: the smallest uniform hull thickness that passes the declared load case.
- Reuse the existing mesh, solve and failure-index code; no new dependencies.
- Stay an advisor: opt-in, never blocking, exit 0, stated skip on failure.

**Non-Goals:**
- Regional thickness (step 2). Needs a way to vary thickness per face, which `addThickSolid` with one offset cannot do, and the slicer-vs-model question is unresolved.
- Auto-applying `t_req` to the plan or the part script. The author decides.
- Infill contribution, orthotropic stiffness, fastener-patch contact (separate items in `documentation/todo-simulation.md`).

## Decisions

**Search on the hull, re-meshing per trial.** Thickness changes the geometry, so each trial is a full mesh + solve. Scaling a single solve is not valid: for a plate in bending, stress goes like `1/t^2`, in tension like `1/t`, and for a general part the exponent is unknown. Alternative considered: assume `fi ~ 1/t^2` and solve once. Rejected: wrong for tension and for load paths that change with thickness, and it would present a guess as a result.

**Algorithm: log-log secant over whole wall loops.** Trial thickness is `loops * line_width` (profile `motion.line_width_mm`, else nozzle), so the answer is directly printable and the search space is a short integer range.
1. Solve at the floor `ceil(wall_min_mm / line_width)` loops. If it passes, stop (`floor_governs`).
2. Solve at the cap: largest loop count with thickness strictly under half the smallest bbox extent. If it fails, stop (`solid_insufficient`).
3. Otherwise bracket `[t_fail, t_pass]`. Predict the next `t` from a straight line through the two points in `log t` vs `log fi_p99` (target `1/SF`), clamp it inside the bracket, solve, shrink the bracket. Stop when pass and fail loop counts are adjacent, or after 8 solves.
Log-log secant converges in 2-3 steps for power-law-like response, and the bracket makes it safe when the response is not. Alternative: plain bisection, which needs about 6 solves for the same 5% window; costs roughly twice as much for no benefit.

**Criterion: best candidate orientation, `fi_p99`.** `fi_p99` is already what downstream consumers use because it is mesh-insensitive; `fi_max` would chase a re-entrant corner and push `t_req` up for a problem thickness does not fix (the existing concentration hint covers that). Taking the best candidate means `t_req` answers "if printed in the best pose"; `governing_candidate` says which pose that was so the author can orient accordingly. Alternative: the authored frame only. Rejected: ignores the anisotropy the spec already models and would report a larger `t_req` than a good orientation needs.

**Cap from the bounding box.** `0.5 * min(bbox extent)` is exact for a box and an upper bound for non-convex parts; the exact cavity-closing thickness is not computed. A gmsh failure at a trial is a stated skip, not silently treated as the solid limit.

**Safety factor.** `default_safety_factor` (2.0) already lives in `material_properties.json`; `--safety-factor` overrides for one run. Pass is `fi_p99 <= 1/SF`.

**Output shape.** A `required_thickness` block next to the existing result fields, so `print_orientation.py --fem-stress` keeps working on the same JSON. The mode runs the default solve first (it is the floor trial), so the existing fields describe the declared thickness.

**Code shape.** Thread `wall_thickness_mm` through `run_fem_check` as an optional argument (default `_resolve_shell_thicknesses`), pull the mesh-to-`fi_p99` body into a helper used by both the single solve and each trial, and add `search_required_thickness`. No class, no new module.

## Risks / Trade-offs

- [Cost: 3-6 mesh+solve cycles] -> opt-in flag; a coarse `--mesh-size` is the author's lever, as already documented.
- [`fi_p99` is mesh-dependent near a load footprint, so `t_req` inherits that noise] -> result echoes the mesh size; phase3 guidance to re-run finer applies unchanged.
- [Load footprint stress dominates and thickness does not reduce it] -> search reports `solid_insufficient`, hint points to geometry/load path.
- [Global value overstates the need on lightly loaded regions] -> stated plainly in `assumptions`; regional is the follow-up.
- [Non-convex parts: the bbox cap is approximate; a thin local feature can make gmsh fail at a trial] -> stated skip naming the thickness.

## Open Questions

- Regional thickness (step 2): from the slicer (per-region wall-loop counts or modifier meshes, needs Orca-family slicing) or from the model (per-face offset on the hull, then a thickness field)? Not decided here.

Resolved: `t_req` is a whole number of wall loops (user decision at apply).
