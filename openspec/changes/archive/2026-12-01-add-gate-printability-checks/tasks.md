## 1. Profile plumbing

- [x] 1.1 Add `units.printer_limits(plan_path)` returning `build_volume_mm`, `nozzle_mm`, `line_width_mm` (each `None` when absent), reusing the `layer_height_mm` profile lookup
- [x] 1.2 Have `run_gate` read it once and pass the values into `_analyze_stl`; add the five new types to `PRINT_ONLY_TYPES`

## 2. build_volume

- [x] 2.1 Add `mesh_io.build_volume_metrics` (Z extent, XY footprint fit with free yaw, extreme-point location)
- [x] 2.2 Emit `build_volume_exceeded` (`error`) in `_analyze_stl`; test with a too-tall box, a bar that fits only yawed, and a fitting box

## 3. floating_region

- [x] 3.1 Add `mesh_io.floating_regions` (flat downward faces above first layer, nothing beneath within one layer, excluding bridge/overhang regions)
- [x] 3.2 Emit `floating_region` (`warning`); test with a hovering block, a resting block, and a shelf off a wall that must not fire

## 4. hole_ceiling

- [x] 4.1 Add `mesh_io.hole_ceilings` (flat downward face closing a vertical cylindrical bore)
- [x] 4.2 Emit `hole_ceiling` (`warning` over `bridge_max_mm`, else `info`) with teardrop/sacrificial-layer hint; test a round void ceiling and a plain block

## 5. thin_pin and small_text

- [x] 5.1 Add `mesh_io.thin_pins` (vertical-face groups facing outward)
- [x] 5.2 Add `mesh_io.thin_strokes` (cluster of 3+ narrow raised/recessed strokes)
- [x] 5.3 Emit `thin_pin` and `small_text` (`warning`), skipped when profile values are missing; tests with a 0.6 mm post, a 3 mm post, 0.25 mm raised strokes, 0.25 mm grooves, 0.8 mm strokes

## 6. Integration and docs

- [x] 6.1 Add a gate-level test per check asserting the typed finding appears in `run_gate` JSON with its location, and a `design_intent: "cad"` test asserting all five are dropped
- [x] 6.2 Document each finding type, its keys and severity in `reference/scripts.md` (quality_gate entry)
- [x] 6.3 Run `uv run pytest tests/test_mesh_io.py tests/test_quality_gate.py` and `uv run ruff check src tests`
