## Context

`fem_check.py` meshes the part's wall shell (outer solid minus an inward offset cavity),
then selects BC nodes with `_nodes_in_footprint`: every node within `r` of the anchor's
`position_mm`, where `r = diameter_mm/2` or `max(size_mm)/2`. Three failures follow:

- `position_mm` is the feature's bbox centre (that is how `feature_presence_check.py`
  matches it), so for a bore it is the middle of the hole. The bore wall is at distance
  `sqrt(r^2 + z^2) >= r` from that point: only one ring of nodes qualifies.
- For a rectangular pad the sphere reaches through the wall into cavity-side nodes and
  interior nodes, fixing material that touches nothing.
- Nothing checks that the selection resembles the declared interface, so a wrong
  `position_mm` still yields a solve with an authoritative failure index.

`mesh_step` already returns `boundary_tris` (outer surface and cavity surface triangles).

## Goals / Non-Goals

**Goals:**
- Apply BCs on the part's real outer surface where the interface touches it.
- Turn a mis-declared anchor into a stated skip, not a number.
- Keep the "never infer BCs from geometry" rule: where the patch is comes from the plan;
  geometry only confirms it.

**Non-Goals:**
- Contact mechanics (gap/friction, separation): patches stay fully fixed or uniformly
  loaded, linear static.
- Screw-head / washer annulus patches, preload, or bolt stiffness.
- Round flat contact pads (`diameter_mm` on a non-bore interface) or non-rectangular pads.
- Any plan-validation finding for a missing `axis`: `fem_check.py`'s skip covers it.

## Decisions

### Patch kind follows the size field already declared

`diameter_mm` -> fastener patch (bore wall); `size_mm` -> contact patch (flat face). No
new `kind` field: the size field already distinguishes a round hole from a rectangular
pad, and both are what `feature_presence_check.py` validates.
*Alternative*: key off `interfaces[].type` (screw_mount etc.) - rejected, the original
FEM design already rejected type-derived grounding as silently wrong for unlisted types.

### One new field: `interfaces[].axis`

`[x, y, z]` in build pose, normalised by the reader. Bore axis for a fastener (sign
ignored); outward face normal for a contact (sign used). Required only by `fem_check.py`.
*Alternative*: estimate the axis from nearby triangle normals (PCA) - rejected, it is
geometry inference of a BC, which is exactly the mis-declaration path this change closes.
*Alternative*: reuse `wall` - rejected, it is free text ("north", "top").

### Fastener patch

Boundary triangles whose three nodes lie at radius `r` (within `tol`) of the axis line
through `position_mm`, and whose normal is near-perpendicular to the axis
(`|n . a| < 0.5`). `tol = min(mesh_size, wall_mm) / 2`, which is below `wall_mm`, so the
cavity surface (one wall thickness further out) is excluded. A band, not `<= r + tol`:
with only an upper bound, a misplaced axis picked up cavity-side walls arranged
symmetrically around it, and the centroid guard passed (found while implementing).

### Contact patch

Boundary triangles with outward normal within 30 deg of `+axis` whose centroid projects
inside the `[w, h]` rectangle around `position_mm`. `w`/`h` map to the two build-pose
coordinate axes other than the one `axis` is closest to, in x, y, z order. Of those, keep
the triangles within `tol` of the largest projection onto `axis` (the outermost face).
Candidates must lie within `max(w, h)` of `position_mm` along the axis, so an anchor
declared far off the part along its axis finds nothing. This works whether
`position_mm` sits on the face or at the pad's bbox centre, and the cavity face that
also faces `+axis` lies a wall deeper, so it is dropped.

Outward normals: triangle winding from gmsh is not trusted; orient each normal away from
the fourth node of the tet that owns the triangle, found by matching the triangle's
sorted node triple against all tet faces (`_surface`; `mesh_step` is unchanged).
*Alternative*: `trimesh.fix_normals` on the boundary mesh - rejected, the shell has two
closed boundaries (outer + cavity) and per-tet orientation is exact and cheap.

### Anchor guard

- Empty patch -> skip: `"<applied_at|grounded_at> '<name>': no surface of the part at
  position_mm along axis -- check position_mm/axis"`.
- Coverage below `MIN_PATCH_COVERAGE = 0.5` -> skip naming the coverage. Contact:
  `patch_area / (w * h)`. Fastener: `patch_area / (2 * pi * r * L)`, `L` the patch's
  measured length along the axis (no depth field needed; a true bore gives ~1.0, the
  misplaced-axis case above ~0.09).
- Fastener: area-weighted patch centroid's radial offset from the axis above
  `0.25 * r` -> skip (a full bore centres on its axis; a half-bore sits ~0.64 r off).

Thresholds are module constants, starting values like `CONCENTRATION_THRESHOLD`.

### Area-weighted load

Each loaded triangle contributes `area/3` of its share to each of its nodes, so the
nodal forces sum to `magnitude_n` and represent a uniform traction over the patch, instead
of one equal share per node regardless of mesh density.

### Result echo

Each resolved set reports `name`, `kind` (`fastener`/`contact`), `node_count`,
`area_mm2`, `coverage`, `centroid_mm`. Replaces the current node-count +
centroid echo.

## Risks / Trade-offs

- [Existing plans with load cases lack `axis`] -> they skip with a reason naming `axis`;
  the result is advisory, the skip is the honest answer, and the planner prompt now
  declares it.
- [A bore patch also picks up a coaxial second bore on the same line] -> rare; the echoed
  area makes it visible. Not guarded.
- [Thresholds (0.5 coverage, 0.25 r offset, 30 deg) are uncalibrated] -> module
  constants, stated in the result reason when they trip.
- [Contact face at an oblique axis: rectangle orientation is approximate] -> in-plane
  axes come from the nearest coordinate axis; documented, coverage guard catches gross
  misfits.

## Migration Plan

Single change; no data migration. Rollback = revert the commit.

## Open Questions

- Should a fastener patch be restricted to the bore length a screw actually engages
  (needs a depth field)? Deferred until a real case needs it.
