# Design

## Context

Classification of the 51 `src/` scripts with a `__main__` block, from caller analysis
(prompts/agents/commands, `src/` imports and subprocess spawns, tests):

- Prompt-called (~33): keep the CLI.
- Process boundary (`run_cadquery_model`, `run_model_shim`, `render_preview`, `step_worker`):
  spawned as subprocesses for timeout, OCC-segfault isolation and a clean namespace. Keep.
- Code-only (13, `minimal_cutout_search` excluded by decision): no prompt names them; every real caller imports them.

Per-script caller verdict for the code-only set:

| Script | Real caller | Action |
|---|---|---|
| assembly_interference_check, plate_clearance_check, keep_out_check, kinematic_check | `quality_gate` import | drop CLI |
| gridfinity_check, edge_treatment_check, feature_presence_check, fin_placement | `quality_gate` / `print_orientation` import | drop CLI |
| feature_frame | `preview`, `render_preview` import | drop CLI |
| probes | `oracle`, `quality_gate`, `step_worker` import; `plan` CLI only in `reference/scripts.md` | drop CLI |
| preview | `render_preview`, `export_design_stl`, `render_labeled` import | drop CLI |
| export_design_stl, render_labeled | `build_template.write_labeled_previews` import | drop CLI, drop file hand-off |
| minimal_cutout_search | none (only its test and docs rows) | keep as is (user decision) |

Before deleting each CLI the implementer re-greps the callers (`src/`, `tests/`, `skill/`,
`agents/`, `prompts/`, `templates/`, `commands/`, `SKILL.md`, `skill_permissions.json`) and
stops on the first hit that is a prompt or a spawn, not an import.

## Goals / Non-Goals

**Goals:**
- Functions are the only interface between Python modules; a CLI exists only for a prompt or a process boundary.
- No file written solely to be read back by the next function in the same process.
- Docs and the script index describe exactly the CLIs that exist.

**Non-Goals:**
- Touching prompt-called CLIs, their JSON contracts, or `run_cadquery_model`'s subprocess isolation.
- Replacing argparse boilerplate in the remaining CLIs with a shared helper (separate change).
- Changing `write_assembly`'s `stl/` meshes: they are read by a later, separate `quality_gate.py` invocation, so they are a real cross-process hand-off.

## Decisions

1. **Delete the CLI, keep the function.** `run_*` / `suggest_fins` / `feature_frame` signatures are unchanged, so `quality_gate` needs no edit. Alternative (keep CLIs as "dev tools") rejected: untested drift, and the docs imply they are supported.
2. **`telemetry` loses nothing.** `timed_cli` only fires when run as a CLI; the in-process path never logged. The `attempt-telemetry` requirement is reworded accordingly.
3. **`export_design_stl` returns `{success, shape, features, errors}` in memory; `render_labeled` takes a mesh and the feature list.** Tessellation happens once in `build_template` (via a small helper in `export_design_stl`) and the `trimesh` mesh is passed on. No `<id>_design.stl`, no `<id>_design.features.json`.
4. **Cache key moves into the PNG.** `write_labeled_previews` currently skips a part when `<id>_design.features.json` holds a matching `source_script_hash` and the STL and PNG exist. With the sidecars gone, store the hash as a PNG text chunk (`PIL.PngImagePlugin.PngInfo`, already imported via Pillow) and compare on the next build. Alternative: keep a tiny `.hash` file; rejected as another sidecar.
5. **Tests:** every subprocess test of a removed CLI becomes a direct call; the CLI exit-code scenarios are dropped, the issue-list scenarios stay.
6. **Specs:** four deltas (labeled-preview, attempt-telemetry, gridfinity-support, breakaway-support-fins). `reference/scripts.md` is the contract doc and is edited in place, not through a delta.

## Risks / Trade-offs

- A human or an out-of-tree script may still run a removed CLI (README lists flags for six of them). Mitigation: README and `reference/` rows removed in the same change; the repo is the skill's only consumer.
- `<id>_design.stl` may be wanted by someone inspecting the preview dir. Mitigation: the labeled PNG is the product; if the mesh is needed, call `export_design_stl` from a REPL.
- PNG-metadata cache is new code in `render_labeled`/`build_template` (about 10 lines). Covered by the "Unchanged part is not re-rendered" scenario and a test.
- `vulture_whitelist.txt` and `SYMBOLS.md` baselines shift; regenerate rather than hand-edit.

## Shim result record (stdout instead of sidecar files)

`run_model_shim.py` is a real process boundary (kept), but it handed four results to the wrapper
through files in the run dir: `shim_timing.json`, `checks_result.json`, `brep_check.json`,
`deliver_manifest.json` (the last announced by the `CQ_DELIVER_MANIFEST` env var). The shim now
prints each as one marker line on stdout, `@@cq-shim@@ {"<key>": <value>}`, with keys `timing`,
`checks`, `brep`, `deliver`. The wrapper parses and strips those lines from the `stdout` it reports
(the JSON contract key `stdout` is unchanged) and passes the values to `_brep_errors`,
`_check_errors` and `_handle_deliver` as arguments. Timing is emitted before the script runs, so a
crashing script still reports `cadquery_import_ms`. `CQ_DELIVER_MANIFEST` is replaced by the
presence of `CQ_DELIVER_FORMATS`. STL files stay files: they are the geometry the wrapper analyzes.
`measure_brep.py` needs no change (a library with no CLI).

## Part B (separate change)

The assembled-pose `stl/` files and manifest read by the whole-model checks are handled by the change `assemble-in-process`. Not part of this change; the checks keep their `stl_dir` signatures here.

## Resolved Questions

- `<id>_design.stl` is read by nothing besides `render_labeled`: both the STL and the `.features.json` writes go (confirmed).
- No live instruction invokes `probes.py plan`: the CLI goes (confirmed).
- `minimal_cutout_search` stays, with its CLI, test and spec `minimal-cutout-search` (user decision).
