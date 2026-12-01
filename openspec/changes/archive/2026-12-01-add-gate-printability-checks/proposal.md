## Why

`quality_gate.py` covers overhang, bridges, fins, watertightness, thin walls, brim and edge treatment, but five printability checks that nurb (Shpigford/nurb, rated High in `documentation/related_projects.md`) runs on the posed solid are missing. A model can pass the gate and still not fit the bed, start a region on air, bridge a blind-hole ceiling, or contain pins and text thinner than one extrusion line. Issue #403.

## What Changes

- Add five print-pose checks to the gate, each emitting a typed finding with the shared `{source, severity, type, message, hint}` contract plus a print-pose location:
  - `build_volume_exceeded`: posed bounding box vs `profile.json` `build_volume_mm` (the field `orca_profile.py` already writes and nothing reads).
  - `floating_region`: a downward face above the bed with nothing beneath it within one layer, distinct from an angled overhang.
  - `hole_ceiling`: the flat ceiling of a blind or counterbored hole (an unsupported bridge inside a hole), hint naming teardrop / sacrificial layer.
  - `thin_pin`: a free-standing pin or post whose cross-section is under the line width (or nozzle) threshold, so it prints as perimeters only.
  - `small_text`: raised or engraved strokes narrower than the nozzle can print.
- Findings are advisory (`warning`), except `build_volume_exceeded`, which is `error` when a printer profile supplies a volume and the part cannot fit in any bed-flat pose it was given. Plan constraints may promote any of the five to blocking, matching the existing per-constraint pattern.
- All five are in `PRINT_ONLY_TYPES` (dropped under `design_intent: "cad"`).
- Each finding names the location (and face, where one exists) it fired on.
- Document each type in `reference/scripts.md` and add one tripping fixture test per check.

## Capabilities

### New Capabilities
- `build-volume-check`: posed bounding box against the printer profile's build volume.
- `floating-region-detection`: regions whose lowest layer would print on air.
- `hole-ceiling-detection`: unsupported flat ceilings of blind/counterbored holes.
- `thin-pin-detection`: free-standing pins thinner than the extrusion line.
- `small-text-detection`: raised/engraved strokes narrower than the nozzle.

### Modified Capabilities
None. The gate reading `build_volume_mm`, `nozzle_mm` and `motion.line_width_mm` from `profile.json` adds no requirement to `printer-profile-config`; a missing field skips the dependent check.

## Impact

- `src/quality_gate.py` (new stage inside `_analyze_stl`, `PRINT_ONLY_TYPES`, profile reader), `src/mesh_io.py` (new mesh helpers), `src/units.py` (profile accessor), `reference/scripts.md`, `FILES.md` only if a new file is added.
- Tests: `tests/test_mesh_io.py`, `tests/test_quality_gate.py` (or a new `tests/test_quality_gate_printability.py`).
- No new dependencies (trimesh/numpy already used). No change to the existing JSON keys.
