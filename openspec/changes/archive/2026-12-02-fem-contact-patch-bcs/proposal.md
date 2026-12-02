## Why

`fem_check.py` fixes and loads every mesh node inside a sphere of radius `diameter_mm/2`
(or `max(size_mm)/2`) around an interface's `position_mm` (issue #384). That selection
grabs interior shell nodes and cavity-wall nodes, misses most of a bore (its wall sits at
distance >= r from the bore centre, so only one ring of nodes qualifies), and, when an
anchor is mis-declared, still returns a solve: a confident wrong number. The advisor's own
design lists this as its top risk; echoing node counts is the only mitigation today.

## What Changes

- Boundary conditions are applied on a **surface patch** taken from the meshed part's
  outer boundary triangles, never from a volume sphere:
  - a **fastener patch** for a round interface (`diameter_mm`): the bore wall around the
    interface's axis line through `position_mm`;
  - a **contact patch** for a rectangular interface (`size_mm`): the outermost face whose
    outward normal matches the interface's axis, inside the `[w, h]` footprint.
- New optional interface field `axis` (`[x, y, z]`, build pose): the bore axis of a
  fastener, or the outward normal of a contact face. `fem_check.py` requires it on every
  `applied_at` / `grounded_at` interface.
- The applied load is distributed **area-weighted** over the patch triangles instead of
  equally per node.
- **Anchor guard**: an empty patch, a contact patch covering under half its declared
  footprint area, or a fastener patch that does not surround its axis makes the result
  `status: "skipped"` naming the anchor, instead of solving on the wrong region.
- The result echoes, per resolved set: name, patch kind, node count, patch area, coverage,
  and centroid.
- **BREAKING** (advisory output only): a load case whose anchor interfaces declare no
  `axis` now skips where it previously solved on the sphere selection. The sphere
  selection is removed, not kept as a fallback.
- Planning prompt rule 10 tells the planner to declare `axis` on load-case anchors.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `fem-stress-advisor`: boundary conditions resolve to surface contact/fastener patches
  with an area-weighted load and a coverage guard; the skip requirement gains the
  missing-`axis` and anchor-mismatch cases.
- `planning-phase`: interfaces may declare `axis`, and load-case anchor interfaces are
  told to declare it.

## Impact

- `src/fem_check.py`: patch selection, area-weighted load, guard, result fields;
  `_footprint_radius` / `_nodes_in_footprint` deleted.
- `src/build_plan_schema.json`: optional `interfaces[].axis`.
- `prompts/planning.md` rule 10; `reference/scripts.md` `fem_check.py` row.
- `tests/test_fem_check.py`: patch, guard, and skip cases.
- `documentation/todo-simulation.md`: remove the resolved follow-up.
- No new dependencies; `fem` dependency group unchanged.
