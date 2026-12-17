## Context

- `measure_brep.py` already exists (issue #460): `min_distance`, `intersection_volume`, `volume`, `run_checks`, imported by `run_model_shim.py`. No CLI yet.
- `run_cadquery_model.py::_compute_geometry` reads bbox/volume/weight from the STL via trimesh. The shim already evaluates every body's B-rep (`brep_check.json` sidecar, one entry per union uid) and the wrapper reads sidecars from the run dir (`_brep_errors`, `_check_errors`).
- Mesh-only today and staying so: watertight/non-manifold, `disconnected_body`, `face_count`, `thin_regions` (ray-cast wall thickness), overhang. These are mesh properties or have no B-rep equivalent in scope.
- Issue #459 proposed a `faces` listing with indices. Its open question (indices unstable across edits) is resolved here by dropping the listing and picking faces by point.

## Goals / Non-Goals

**Goals:**
- Builder's validate `geometry` bbox/volume/weight exact, from B-rep.
- A CLI for exact distance/radius/diameter/bbox/volume/area that the builder and auditor can run.

**Non-Goals:**
- Face listing, `--dir`, `--min-area`, `build_id`, tags (issue 5).
- `angle` and `thickness` kinds (no caller; add with one).
- Replacing mesh-based thin-region, watertight or overhang analysis.
- Measuring the assembly or print pose (build pose only).

## Decisions

1. **Sidecar, not re-exec.** The shim writes `brep_geometry.json` `{uid: {bbox:[x,y,z], volume_mm3}}` from the same bodies it already BRepChecks; `_run_geometry_checks` overlays it on the mesh result per union. Alternative (wrapper re-imports the script) costs a second script run. Fallback to mesh when the sidecar or a uid is absent keeps scripts that write their own STL working.
2. **Volume source.** `Shape.Volume()` for the body. `bbox` via `BoundingBox()` (exact/optimal in CadQuery). Mesh `is_volume` guard disappears for these two values; the mesh checks still report non-watertight.
3. **Point selectors.** A face is "the face nearest point P" via `BRepExtrema_DistShapeShape` / `Face` distance to a vertex at P; ties go to the larger area. Survives any edit that keeps the face near that point, and needs no index or tag. Matches how the plan already states positions (`position_mm`, probes).
4. **CLI shape.** `measure_brep.py measure <script> --kind K [--a x,y,z] [--b x,y,z] [--part UID]`, subcommand kept so `faces` can be added later without breaking calls. Script runs through `runpy` in a temp cwd like the shim; output JSON mirrors the wrapper's `success/errors` contract (typed `type/message/hint`). Exit 0/1.
5. **Radius/diameter** from the face's underlying surface (`BRepAdaptor_Surface`: cylinder or sphere); other surface types are an error naming the type.
6. **Agents.** Builder gets the command in its Commands block (one line). Audit prompt gains `{{SKILL_DIR}}` and `{{SCRIPT}}` fills in `render_audit` (the script is already a parameter) and the rule line "Exact numbers ... checked by programs" changes to point at the command. The auditor still never reads the script source; the CLI only prints numbers.
7. **Permissions.** `skill_permissions.json` mirrors the eight `measure_stl.py` entries for `measure_brep.py`, since sub-agents are blocked without them.

## Risks / Trade-offs

- Exact volume/bbox differ slightly from the old mesh numbers (bbox up to the tessellation tolerance). Tests with mesh-derived expectations may need updates; dimension checks use a 1.0 mm tolerance so behavior is unchanged in practice.
- Imported B-spline STEP solids: `Volume()` and bbox can be unreliable (see memory note on STEP imports). Mitigation: if the B-rep volume is non-positive or non-finite, fall back to the mesh values for that union.
- Point selectors are ambiguous on edges/corners shared by several faces; ties resolved by area, and the output echoes the picked face's surface type, normal/axis and area so the caller can see what was measured.
- Distance of a face to itself or touching faces returns 0; documented, not an error.
