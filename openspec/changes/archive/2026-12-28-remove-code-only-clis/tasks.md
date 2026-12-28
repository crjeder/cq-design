## 1. Confirm callers

- [x] 1.1 For each of the 13 scripts, grep callers in `src/`, `tests/`, `skill/`, `agents/`, `prompts/`, `templates/`, `commands/`, `SKILL.md`, `skill_permissions.json`, `bundle_project.py`, `deliverables.py`; record any prompt or spawn hit and keep that CLI

## 2. Remove in-process-only CLIs

- [x] 2.1 Remove `main()`, argparse setup and the `__main__` / `timed_cli` block from `assembly_interference_check`, `plate_clearance_check`, `keep_out_check`, `kinematic_check`
- [x] 2.2 Same for `gridfinity_check`, `edge_treatment_check`, `feature_presence_check`, `fin_placement`
- [x] 2.3 Same for `feature_frame`, `probes` (`plan` subcommand), `preview`
- [x] 2.4 Drop imports and helpers that become unused (`add_plan_argument`, `emit_issues` call sites if now unreferenced; check `vulture`)
- [x] 2.5 Convert subprocess-based tests (`test_gridfinity_check`, `test_feature_frame`, `test_probes`, preview/render_preview tests that shell out to a removed CLI) to direct calls

## 3. Drop the export/render file hand-off

- [x] 3.1 `export_design_stl`: return `{success, shape/mesh, features, errors}` in memory; delete the STL and `.features.json` writes and `main()`
- [x] 3.2 `render_labeled`: accept a mesh and a feature list instead of file paths; delete `main()`; write the script hash into the PNG text chunk
- [x] 3.3 `build_template.write_labeled_previews`: use the in-memory path; skip a part when the PNG's stored hash equals `script_hash(script)`
- [x] 3.4 Update `tests/test_export_design_stl.py` and `tests/test_render_labeled.py`; add a test for "unchanged part is not re-rendered"

## 3b. Shim result record

- [x] 3b.1 `run_model_shim.py`: emit `timing`, `checks`, `brep`, `deliver` as `@@cq-shim@@` stdout lines; write no sidecar JSON; key delivery on `CQ_DELIVER_FORMATS`
- [x] 3b.2 `run_cadquery_model.py`: parse and strip the marker lines from `stdout`; pass the values to `_brep_errors`, `_check_errors`, `_handle_deliver`; drop the sidecar reads and `CQ_DELIVER_MANIFEST`
- [x] 3b.3 Update `tests/test_import_solid.py::test_mesh_sidecar_maps_to_invalid_mesh` and add a test that marker lines never reach the reported `stdout`
- [x] 3b.4 Update `reference/scripts.md` rows for `run_model_shim.py` and `run_cadquery_model.py`

## 4. Docs

- [x] 4.1 `CLAUDE.md`: add the rule "a CLI exists only for a prompt or a process boundary; code calls functions" under Key Constraints; fix any line naming a removed CLI
- [x] 4.2 `README.md`: remove the flag entries for the removed CLIs (about lines 294-300); keep prompt-called ones
- [x] 4.3 `FILES.md`: reword the lines for `export_design_stl`, `render_labeled`, `feature_frame` ("standalone CLI"), `fin_placement`
- [x] 4.4 `reference/scripts.md`, `reference/gridfinity.md` (CLI row), `reference/support_fins.md`: describe functions, not CLIs; reword the `timed_cli` wrapper list
- [x] 4.5 Run `uv run python src/gen_symbols.py` to refresh `SYMBOLS.md`

## 5. Verify

- [x] 5.1 `uv run ruff check src tests evals && uv run ruff format --check src tests evals`
- [x] 5.2 `uv run vulture` and `uv run pylint src`; shrink the whitelist, do not grow it
- [ ] 5.3 `uv run pytest tests/` passes; spot-check a build produces `<id>_preview_labeled.png` and no `_design.stl` / `.features.json`
