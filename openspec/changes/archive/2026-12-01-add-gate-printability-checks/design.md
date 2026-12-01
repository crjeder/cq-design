## Context

`quality_gate._analyze_stl` loads the part STL, applies the print-orientation `rotate`, then runs trimesh/numpy checks (`mesh_io.overhang_metrics`, `brim_metrics`, `min_horizontal_gap`, `fold_metrics`). Each emits `{source, severity, type, message, hint, ...}`; `_classify_action` routes by severity; `PRINT_ONLY_TYPES` drops print findings for `design_intent: "cad"`. `profile.json` already carries `build_volume_mm {x,y,z}`, `nozzle_mm` and `motion.line_width_mm` / `motion.layer_height_mm`, but only `layer_height_mm` is read by the gate (`units.layer_height_mm`).

## Goals / Non-Goals

**Goals:**
- Five mesh-only checks in print pose, no CadQuery, no slicer, each with a located finding.
- Advisory by default; no change to existing finding keys.

**Non-Goals:**
- Exact B-rep analysis (nurb runs on the exact solid; here the mesh is the gate's input).
- Auto-fixing, or re-picking orientation to satisfy a check.
- Reading text content or fonts: `small_text` is geometric only.

## Decisions

1. **One module of helpers in `mesh_io.py`, one stage call in `_analyze_stl`.** Each check is a pure `mesh -> dict` helper (`build_volume_metrics`, `floating_regions`, `hole_ceilings`, `thin_pins`, `thin_strokes`) beside the existing metrics, returning a count, a measured value and up to 5 print-pose locations. `_analyze_stl` turns them into findings. Alternative (new `printability.py`) rejected: the helpers share `bed_mask_from`/`triangles_center` and tests already live in `test_mesh_io.py`.

2. **Profile values arrive as arguments, not read inside the mesh code.** `run_gate` reads `profile.json` once (extending the `units.layer_height_mm` pattern with a small `units.printer_limits(plan_path)` returning `build_volume_mm`, `nozzle_mm`, `line_width_mm`, each `None` if absent) and passes them to `_analyze_stl`. A missing profile or field skips only the dependent check (`build_volume`, `thin_pin`, `small_text`); `floating_region` and `hole_ceiling` need only `layer_height_mm`.

3. **build_volume: fit test over bed-flat yaw, not the raw box.** The posed bbox x/y extents are compared to the bed after allowing the best rotation about Z (min-area-rectangle of the footprint hull via `trimesh`'s oriented bounds on the XY hull); z extent against `z`. Reason: the pose fixes up/down, but yaw is free in a slicer. Over-limit by any axis is `error` (it cannot be printed), message states the part extent, the bed and the axis, location is the extreme vertex.

4. **floating_region: flat down region anchored on no side.** Flat down faces (`nz < -0.9999`) are grouped into connected regions. A region is floating when it is above the first-layer band, no up-facing face lies within one layer beneath its XY bbox, and none of its boundary edges has a neighbouring face descending from it (a shelf or bridge is anchored by a wall that continues below; a floating region is the local-minimum start of an island). Shares a boundary-neighbour helper with decision 5. Alternative (layer slicing diff) rejected as slower and noisier.

5. **hole_ceiling: flat down region enclosed by descending walls.** A flat down region above the bed whose boundary edges neighbour only vertical faces, at least half descending, with any ascending ones (a counterbore's inner opening) lying inside the descending loop, and a round-ish footprint (bbox aspect under 1.3), is a ceiling. It is often also a bridge to `overhang_regions`; this check reports the hole case separately with the diameter and the hint "teardrop or sacrificial layer" so the finding is actionable. Info/warning: `warning` when diameter exceeds `bridge_max_mm`, `info` otherwise.

6. **thin_pin and small_text are face-grouping checks, no sectioning (no shapely).** `thin_pin`: connected groups of vertical faces whose normals point away from the group axis (a post, not a hole), footprint short side under `2 * line_width_mm`, long side at most twice the short side, height at least `3 * short side`. `small_text`: flat up-facing regions (letter tops, groove floors) bounded only by vertical walls at most 2 mm tall; stroke width is `2 * area / perimeter`; 3 or more strokes under `nozzle_mm` within 15 mm form a cluster. A single thin stroke is `thin_interface` territory, so the cluster rule avoids duplicates. Thresholds are module constants like `BRIM_*`.

7. **Severity.** `build_volume_exceeded`: `error`. The other four: `warning` (`hole_ceiling` `info` for small bores). `_ACTION_OVERRIDE` is unchanged; defaults give `fix` for the error and `warn_only` for the rest. A plan `constraints` flag for promotion is out of scope here (#328/#332 own advisory-vs-blocking policy); the finding types are stable so those issues can key on them.

8. **Location.** Every finding carries `location_xyz_mm` (or `locations_xyz_mm`) in print pose, matching `overhang_exceeded`, and a `face_normal`/`feature` string where one exists (#337).

## Risks / Trade-offs

- [False positives on curved/organic parts for `floating_region`] -> restrict to flat (`nz < -0.99`) faces and exclude bridge/overhang regions; advisory only.
- [Mesh tessellation hides small pins or merges strokes] -> the gate STL tessellation tolerance is 0.01 mm (`mesh_io.EXPORT_TESSELLATION_TOLERANCE_MM`), well below nozzle scale; tests use fixtures at realistic sizes.
- [Region checks cost time] -> one vectorized label pass over `face_adjacency`, shared by floating, ceiling and stroke checks.
- [build_volume error blocks parts the user will rescale or split in the slicer] -> message says so; only fires when a profile volume exists.
- [Multi-union parts] -> run per union STL like the other checks; findings keep the existing `[uid]` prefix.

## Open Questions

- Should `build_volume_exceeded` be `warning` when the plan marks the part as a sub-assembly to be split? Default to `error` and revisit with #328.
