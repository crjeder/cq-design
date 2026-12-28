# Tasks

## 1. Cut a gauge

- [x] 1.1 Add `src/fit_gauge.py` with the `cut` function: select part, interface (name or index) and union, load with `write_assembly.load_part_unions` under the accepted `rotate`, rotate solid and position, intersect with the cube, move to Z = 0, write through `exporters.export_loaded` (design decisions 1 and 2). Verify in new `tests/test_fit_gauge.py` with a plate holding a bearing seat, in a flat, a flipped and a tilted pose: one valid solid, cylinder radii equal to the part's, lowest point at 0, 32 mm across with the default margin and 42 mm with `--margin 10`, watertight STL.
- [x] 1.2 Add the refusals: `part_not_found`, `interface_not_found`, `interface_not_measurable`, `union_required`, `orientation_missing`, `orientation_stale`, `gauge_empty`, `gauge_disconnected`, `gauge_invalid` (decisions 3 and 8), and `script_error` when the part script raises. Verify with one test per type that can be provoked with real geometry, each asserting that no file was written, plus the two-wall slot that fails with the default margin and succeeds with a larger one.
- [x] 1.3 Verify pose-dependent geometry with a test: a part script using `print_up()` for a teardrop bore, tilted orientation; the gauge equals the intersection of the box with the solid that `write_assembly.assemble` returns for the same orientation (same volume).
- [x] 1.4 Add the `cut` CLI: JSON keys and exit codes from the spec, `gauge_not_small` above half the part's volume, part-script prints sent to stderr. Verify by running it as a subprocess on a script that prints, parsing stdout as JSON, and checking `out/gauge/<union_id>_<interface>.<ext>` for `3mf` and `stl` profiles.
- [x] 1.5 Document `cut` in `reference/scripts.md` (flags, JSON keys, error types), add `fit_gauge.py` and its test to `FILES.md`, and refresh `SYMBOLS.md` with `uv run python src/gen_symbols.py`. Verify a second run of `gen_symbols.py` leaves no diff.

## 2. Suggest a gauge

- [x] 2.1 Add the `suggest` function and CLI: read the plan and `build/<union_id>.quality_gate.json`, apply decisions 4 and 5, return `suggestions` (part, interface, type, `clearance_mm`, `part_weight_g`, and `unions` when there are several) and `skipped`. Import CadQuery only inside `cut`. Verify with JSON-only tests: heavy part, light part, zero clearance, `clearance_opening`, `cad` intent, `copy_of` part, missing report, report with `print_recipe: null`, missing position, and that `cadquery` is not in `sys.modules` after a `suggest` run in a fresh process.
- [x] 2.2 Document `suggest` in `reference/scripts.md` (JSON shape, skip reasons, the 50 g limit and that it is solid weight), add both commands to the script list in `README.md`, and refresh `SYMBOLS.md`. Verify the README commands run as written on a sample project.

## 3. Phase 4 and permissions

- [x] 3.1 In `skill/phase4_deliver.md`, after the `build.py` step, add a short "Fit gauge" part: run `suggest`; when it lists something, offer it in the report as the print to make first, with the interface name and the part weight; run `cut` only on the user's yes or request; do not repeat a declined offer; on an error follow its `hint`. Verify the text covers every scenario of "The gauge is offered, not imposed", and that `tests/test_pipeline_docs.py` passes.
- [x] 3.2 In the same part, describe the result: a fit problem goes to "Post-delivery corrections" in `skill/phase3_build.md`, which value to change, clearance is per side, never edit the gauge, cut again after re-acceptance (decision 7). Add `out/gauge/` to the directory layout for `README.md`. Verify that the referenced section names exist.
- [x] 3.3 Add Bash and PowerShell entries for `fit_gauge.py` to `src/skill_permissions.json`. Verify `tests/test_init_permissions.py` passes.

## 4. Integration check

- [x] 4.1 Run the full test suite split into parallel groups, plus the ruff, vulture and pylint gates from `CLAUDE.md`. Verify all pass with no new `# noqa`.
- [x] 4.2 On a sample project with a bearing housing above 50 g, run Phase 3's orientation and gate steps, then `build.py`, `suggest` and `cut`; change the seat clearance in `parameters.py`, rebuild and cut again. Verify the first gauge has the old radius and the second the new one, and look at a preview of the gauge to confirm that it stands flat.
