## 1. Plan schema and prompt

- [x] 1.1 Add optional `axis` (array of 3 numbers) to `interfaces[]` in `src/build_plan_schema.json`
- [x] 1.2 Add plan-validation tests: `axis: [0, 0, 1]` accepted, `axis: [0, 1]` rejected, no `axis` accepted
- [x] 1.3 Update `prompts/planning.md` rule 10: declare `axis` with `position_mm` and `diameter_mm`/`size_mm` on every `applied_at`/`grounded_at` interface

## 2. Patch selection in fem_check.py

- [x] 2.1 Require `axis` in `_resolve_interface` for load anchors; skip reason names the interface and `axis`
- [x] 2.2 Orient boundary-triangle normals outward via each triangle's owning tet (`_surface`; `mesh_step` unchanged)
- [x] 2.3 Implement the fastener patch (radial band `|radial - r| <= tol` around the axis line, `|n . a| < 0.5`, `tol = min(mesh_size, wall_mm) / 2`)
- [x] 2.4 Implement the contact patch (normal within 30 deg of `+axis`, centroid inside `[w, h]` on the two remaining coordinate axes, outermost layer within `tol`)
- [x] 2.5 Add the anchor guard: empty patch, coverage < `MIN_PATCH_COVERAGE` (0.5, contact and fastener), fastener centroid offset > 0.25 r -> skip naming the anchor
- [x] 2.6 Distribute the applied load area-weighted over the loaded patch triangles in `solve_elasticity`
- [x] 2.7 Echo `name`, `kind`, `node_count`, `area_mm2`, `coverage`, `centroid_mm` per resolved set
- [x] 2.8 Delete `_footprint_radius` and `_nodes_in_footprint`; update the module docstring

## 3. Tests

- [x] 3.1 Update existing fixtures in `tests/test_fem_check.py` to declare `axis`; add a missing-`axis` skip test
- [x] 3.2 Fastener patch test: plate with a through bore, fixed set is only bore-wall nodes, centroid on axis
- [x] 3.3 Contact patch test: pad `position_mm` below the face still selects the outer face, not the cavity face
- [x] 3.4 Guard tests: off-part `position_mm` skips; wrong `axis` sign on a contact skips; offset bore axis skips
- [x] 3.5 Area-weighting test: nodal forces sum to `magnitude_n` and scale with attached area
- [x] 3.6 Run `uv run pytest tests/test_fem_check.py tests/test_plan.py` (with `--group fem` synced)

## 4. Docs

- [x] 4.1 Update the `fem_check.py` row in `reference/scripts.md` (patches, `axis`, guard, result fields)
- [x] 4.2 Remove the resolved boundary-condition item from `documentation/todo-simulation.md`
