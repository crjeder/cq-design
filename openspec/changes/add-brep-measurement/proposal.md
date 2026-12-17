## Why

Builder and auditor only see tessellated numbers: the validate `geometry` block (bbox, volume, weight) is read back from the STL, and an exact distance, radius or area cannot be asked for at all (issue #459). The auditor is told exact numbers are "checked by programs" but has no program to call. B-rep values are exact and cheaper than a mesh load.

## What Changes

- `geometry.bbox`, `volume_cm3` and `weight_g` in the `run_cadquery_model.py` JSON come from the B-rep (written by the shim next to `brep_check.json`), per union, instead of from the STL. `face_count`, watertight, disconnected-body and thin-region checks stay mesh-based: they are mesh properties or have no B-rep equivalent here.
- New `measure` subcommand on `src/measure_brep.py` (CLI): exact `distance`, `radius`, `diameter`, `bbox`, `volume`, `area` on the solid a script returns, with faces picked by a build-pose point (nearest face), not by index.
- `prompts/builder.md` and `prompts/audit.md` tell the agent when to measure instead of reading a preview, and give the command.
- Not included: the `faces` listing and `--dir/--min-area`/`build_id` from the issue. OCC face indices are not stable across edits (the issue's open question); point selectors survive edits and need no index.

## Capabilities

### New Capabilities
- `brep-measurement`: exact B-rep measurement CLI with point-picked faces, available to builder and auditor.

### Modified Capabilities
- `preview-and-validate`: the validate `geometry` bbox/volume/weight source changes from mesh to B-rep.

## Impact

- `src/measure_brep.py` (CLI added; `run_checks` unchanged), `src/run_model_shim.py`, `src/run_cadquery_model.py`.
- `src/skill_permissions.json` (allow `measure_brep.py`), `prompts/builder.md`, `prompts/audit.md`, `FILES.md`, `reference/scripts.md`.
- Tests: `tests/test_measure_brep.py`; existing geometry tests may shift by mesh-vs-exact rounding.
- No new dependency (CadQuery/OCC only).
