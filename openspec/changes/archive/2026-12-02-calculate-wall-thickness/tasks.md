## 1. Refactor the single solve

- [x] 1.1 Thread the shell thickness through a `_solve_hull(..., wall_mm, ...)` parameter (search passes trial thicknesses; `run_fem_check` default path unchanged); confirm existing `tests/` FEM tests still pass unchanged
- [x] 1.2 Extract the mesh -> solve -> per-candidate `fi_p99` body into a helper returning the candidates plus a skip reason, used by the normal path

## 2. Thickness search

- [x] 2.1 Implement `search_required_thickness` over whole wall loops: floor solve, upper-cap solve, log-log secant inside a bracket, 8-solve budget
- [x] 2.2 Compute the upper cap as the largest whole-loop thickness strictly under `0.5 * min(bbox extent)`
- [x] 2.3 Pass criterion: best-candidate `fi_p99 <= 1 / safety_factor`; record `governing_candidate`
- [x] 2.4 Emit the `required_thickness` block (`t_req_mm`, `verdict`, `declared_wall_min_mm`, `safety_factor`, `governing_candidate`, `solves`, `converged`, `assumptions`) and a hint per verdict
- [x] 2.5 Add `--required-thickness` and `--safety-factor` CLI flags; default mode output stays byte-identical

## 3. Tests

- [x] 3.1 Test `floor_governs` (stubbed solve): passes at the floor loop count, exactly one solve
- [x] 3.2 Test `thicken` (stubbed solve): `t_req_mm` is a whole number of loops, passes, and every failing trial is thinner
- [x] 3.3 Test `solid_insufficient` (stubbed solve)
- [x] 3.4 Secant/bracket behaviour covered by the power-law stub in 3.2 (solve count within budget)
- [x] 3.5 Test skip on meshing failure at a trial thickness names the thickness

## 4. Docs

- [x] 4.1 Update the `fem_check.py` row in `reference/scripts.md` with the new flags and result block
- [x] 4.2 Remove the item from `documentation/todo-simulation.md` and link the regional follow-up to #385
- [x] 4.3 Add a line to `skill/phase3_build.md` where it mentions the FEM advisor, on when to use `--required-thickness`
- [x] 4.4 Record the whole-wall-loop decision in the design
