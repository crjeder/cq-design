# Proposal

## Why

Thirteen `src/` scripts carry an argparse `main()` and a `timed_cli` wrapper although no
prompt, agent or command ever invokes them: the only callers are other Python modules
(`quality_gate`, `build_template`, `preview`, ...) that already import them as functions.
The CLI layer is dead surface: extra code, extra docs rows, extra permission entries, and
tests that spawn a subprocess (and a CadQuery import) to exercise an entry point nobody
uses. Two of them also pass data to the next function through a file (`.stl` + `.json`)
that only exists to be read straight back.

## What Changes

- Keep `src/minimal_cutout_search.py`, its CLI, its test and its spec unchanged.
- Remove the CLI (`main()`, argparse, `timed_cli` `__main__` block, `emit_issues` exit path) from
  the modules whose callers are all code: `assembly_interference_check`, `edge_treatment_check`,
  `feature_presence_check`, `fin_placement`, `keep_out_check`, `plate_clearance_check`,
  `kinematic_check`, `gridfinity_check`, `feature_frame`, `probes`, `preview`, `render_labeled`,
  `export_design_stl`. Public functions stay as the only interface.
- Drop the intermediate file hand-off between `export_design_stl` and `render_labeled`:
  `export_design_stl` returns the shape/mesh and feature records in memory and `render_labeled`
  consumes them; no `<id>_design.stl` and no `<id>_design.features.json` is written.
- Keep CLIs that cross a real process boundary or are prompt-called: `run_cadquery_model`,
  `run_model_shim`, `render_preview`, `step_worker`, and all prompt-called scripts.
- Convert tests that call a removed CLI through `subprocess` into direct function calls.
- Update `CLAUDE.md`, `README.md`, `FILES.md`, `reference/scripts.md`, `SYMBOLS.md`
  (`gen_symbols.py`), `vulture_whitelist.txt`, `bundle_project.py` bundle list, and
  `skill_permissions.json` where they list a removed CLI.
- Add a rule to `CLAUDE.md`: a script gets a CLI only when a prompt or a process boundary
  needs one; code-to-code calls import functions.

- Whole-model checks (`kinematic`, `plate_clearance`, `keep_out`, `assembly_interference`) stop reading
  files written for them: today `write_assembly.py` writes `stl/<union>.stl`, `stl/keep_out__*.stl` and
  `stl/export_manifest.json`, and `quality_gate.py --stl-dir stl` reads them back. See design "Part B".

## Capabilities

### New Capabilities

### Modified Capabilities
- `labeled-preview`: export and render become in-process functions; no `.stl`/`.features.json` hand-off file.
- `attempt-telemetry`: tool-call log no longer covers the removed `*_check.py` CLIs.
- `gridfinity-support`: the conformance check is specified as a function and gate stage, not a CLI with exit codes.
- `breakaway-support-fins`: fin placement is specified as a function returning the suggestions, not a script emitting JSON.

## Impact

- Code: 13 modules lose their `main()`; `build_template.write_labeled_previews` changes its cache key (see design).
- Docs: `CLAUDE.md`, `README.md` (CLI flag list, ~L294-300), `FILES.md`, `reference/scripts.md`, `reference/gridfinity.md` (L110 CLI row), `reference/support_fins.md`, `documentation/` mentions left as history.
- Tests: `test_gridfinity_check`, `test_feature_frame`, `test_probes`, `test_export_design_stl`, `test_preview`, `test_render_preview` (only where it shells out to a removed CLI) move to imports.
- No change to prompt-facing CLIs, the pipeline state machine, or the JSON contract of `run_cadquery_model`.
