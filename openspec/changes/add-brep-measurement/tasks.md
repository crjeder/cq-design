## 1. B-rep geometry in validate

- [x] 1.1 `src/run_model_shim.py`: per body write `brep_geometry.json` `{uid: {"bbox": [x, y, z], "volume_mm3": v}}` (B-rep `BoundingBox()` extents and `Volume()`), next to `brep_check.json`
- [x] 1.2 `src/run_cadquery_model.py`: in `_run_geometry_checks`, overlay the sidecar's bbox, volume_cm3 and weight_g on each union's mesh geometry before `_aggregate_geometry`; skip a union when the sidecar is absent or its volume is non-positive or non-finite
- [x] 1.3 Tests: 20 mm cube gives bbox 20/20/20 and volume_cm3 8.0; script writing its own STL still returns geometry from the mesh; update any mesh-rounding expectations in existing geometry tests

## 2. `measure` CLI

- [x] 2.1 `src/measure_brep.py`: point-to-face selector, `--kind distance|radius|diameter|bbox|volume|area`, `--a`, `--b`, `--part`, JSON output with typed `errors`, exit 0/1; keep `run_checks` and its helpers untouched
- [x] 2.2 `tests/test_measure_brep.py`: cube volume matches `Volume()` to 1e-6, bbox 20 each, distance between top and bottom faces is 20.0, radius 4 and diameter 8 on a drilled bore, radius on a planar face fails with a hint, script with no `result` exits 1
- [x] 2.3 `src/skill_permissions.json`: add the eight `measure_brep.py` entries mirroring `measure_stl.py`

## 3. Agent prompts

- [x] 3.1 `prompts/builder.md`: add the `measure` command to Commands and one line: use it for exact distances, radii, areas and volumes instead of reading previews
- [x] 3.2 `src/render_prompt.py` `render_audit`: pass `SKILL_DIR` and `SCRIPT` to `fill`; `prompts/audit.md`: replace "do not estimate them from pixels" with the command and a rule to measure rather than estimate
- [x] 3.3 Test: rendered builder and audit prompts contain `measure_brep.py measure` with the part's script path

## 4. Docs

- [x] 4.1 `FILES.md` and `reference/scripts.md`: update the `measure_brep.py` line (CLI, kinds, point selectors, JSON shape, exit codes) and the validate `geometry` source
- [x] 4.2 Run `uv run pytest tests/` and fix regressions
