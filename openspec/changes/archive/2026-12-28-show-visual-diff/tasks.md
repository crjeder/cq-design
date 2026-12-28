# Tasks

## 1. Face-coloured 3D diff

- [x] 1.1 In `src/diff_models.py`, add the function that assembles B's surface from `common` and `only_b` and classes each face as unchanged, lowered or raised (design decisions 1 and 2). Verify with new tests in `tests/test_diff_models.py`: pocket (walls and floor lowered), added boss (raised), removed boss (only the patch lowered), identical models (none), tube + cross hole (only the hole wall lowered) and the same tube with another triangulation (none).
- [x] 1.2 Replace `_render_png` with the `zbuffer` sheet: two opposite directions by Previous / New / Close-up, back faces culled, hidden coloured faces blended through (decision 6). Verify by counting red and green pixels for a bottom pocket, a small top boss, a closed internal cavity (pale red in both directions) and identical models (none).
- [x] 1.3 Add `--glb` and the `glb` JSON key (null when not written): one flat-coloured mesh per class, turned upright (decision 7). Verify by loading the file back: exactly three colours for a pocket + boss case, and B's Z size along the up axis.
- [x] 1.4 Add column titles, compass direction labels and the caption (colours, removed/added mm3, outer-size change only from 0.05 mm, the 0.05 mm note, the "only in Previous" note for a loose body). Build the caption in a function that returns text; verify by asserting on that text, including that it never contains "front", "left" or "right".
- [x] 1.5 On `not_watertight` and `boolean_failed`, write the uncoloured Previous / New sheet and set `png`, keeping `glb: null`, `success: false`, the typed error and exit code 1; `load_failed` writes nothing. Verify by extending `test_not_watertight` and adding an unreadable-file test.
- [x] 1.6 Remove `matplotlib` from `pyproject.toml` (dependency and mypy override), `src/project_template/pyproject.toml`, `uv.lock` (`uv lock`) and `documentation/SBOM.md`. Verify `grep -rn "import matplotlib\|from matplotlib" src tests evals` is empty, and that `tests/test_diff_models.py`, `tests/test_bundle_project.py` and `tests/test_sbom.py` pass after `uv sync --group dev`.
- [x] 1.7 Update the `diff_models.py` entries in `reference/scripts.md`, `FILES.md` and `README.md` for the face colours, `--glb`, the 0.05 mm limit and the uncoloured fallback. Verify the README command runs as written on two sample STLs.

## 2. Part diff command

- [x] 2.1 Add `src/part_diff.py` (decisions 3 to 5): optional `--accept` mark, mesh, diff against `build/diff_baseline/<name>.stl`, write `preview/<name>_diff.png` and `.glb` unless identical, replace the baseline, print `success` / `errors` / `mark` / `diff`. Verify with `tests/test_part_diff.py`: first version, changed geometry, unchanged geometry (an older picture stays untouched), dict result with a keep-out zone, `--accept` records the mark and a plain run does not.
- [x] 2.2 Cover the failure paths in `tests/test_part_diff.py`: comparison fails (exit 0, baseline replaced, uncoloured picture), script raises with `--accept` (marked, old baseline byte-identical, `script_error`), missing script (exit 1). Verify the tests pass.
- [x] 2.3 Add a test that runs a step script, changes only a parameter in `BUILD_PLAN.json`, runs again and gets a non-identical diff. Verify it passes with the script file unchanged.
- [x] 2.4 Add a stage-sequence test: base shape, features (cavity + feet), the same geometry with `--accept`, and a `_stub` script beside them. Verify the features run reports removed and added volume, the accept run reports `identical`, and the stub has its own baseline.
- [x] 2.5 Add Bash and PowerShell entries for `part_diff.py` and `diff_models.py` to `src/skill_permissions.json`. Verify `tests/test_init_permissions.py` passes.
- [x] 2.6 Document `part_diff.py` in `reference/scripts.md` and `FILES.md`, and refresh `SYMBOLS.md` with `uv run python src/gen_symbols.py`. Verify a second run of `gen_symbols.py` leaves no diff.

## 3. Show it in the design pipeline

- [x] 3.1 In `skill/phase3_build.md`, add one short "Showing the diff" section: when `diff.png` is set, show the picture (inline if the session can display files, else its path) and the `.glb` path, with one line on what changed, removed/added volume and outer-size change; do not read the picture; mention `errors` in one line. Verify the section exists and that 3.2 and 3.3 refer to it instead of repeating it.
- [x] 3.2 In Part loop step 3, on `stage_ready` run `part_diff.py` on `build/<part_id>.py` (or `build/<part_id>_stub.py` for `profile_stub`) before presenting the checkpoint, and say "nothing changed" when `identical`. Verify the step names both scripts and that a failed diff does not delay the checkpoint.
- [x] 3.3 Replace both `script_history.py mark accepted` calls (Write-backs on acceptance, kept gate round) with `part_diff.py build/<part_id>.py --accept`, and point "Dimension edits" and "Post-delivery corrections" to the diff section. Verify `grep -rn "mark accepted" skill` is empty and `restore accepted` is still there.
- [x] 3.4 In `skill/phase4_deliver.md`, exclude `*_diff.png` and `*_diff.glb` from the preview list in step 2 and add `build/diff_baseline/` and the diff files to the directory layout. Verify `tests/test_pipeline_docs.py` passes.

## 4. Show it in the edit command

- [x] 4.1 In `commands/edit.md`, add `--glb build/edit_diff/diff.glb` to the diff call, write `--region=` / `--expect-volume=` with `=` (argparse refuses a value with a leading minus otherwise, so every removal failed), describe the face colours in step 4, and make the report show the picture inline (else its path), the `.glb` path, and the removed and added volume; on the unverified fallback, label it as the rejected edit; on `not_watertight`, say that the change could not be measured. Verify `tests/test_edit_command.py` passes with an added check that its hole edit yields red faces and writes both files.

## 5. Integration check

- [x] 5.1 Run the full test suite split into parallel groups, plus the ruff, vulture and pylint gates from `CLAUDE.md`. Verify all pass.
- [x] 5.2 On a sample project, build one part in stages, ask for one change at a checkpoint, accept it, then change one plan dimension and accept again; run `/cq-design:edit` on a sample STEP file. Verify by eye that each picture and each `.glb` (upright, three colours) shows the change, and record the run times in the pull request.
