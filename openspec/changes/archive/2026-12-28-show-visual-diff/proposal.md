# Proposal

## Why

Issue #347: when an edit task or an improvement round changes geometry, the user is told in words and volumes, and has to spot the change by comparing previews. `diff_models.py` exists, but only `/cq-design:edit` calls it, and its picture does not show the change: in a trial, a 2100 mm3 bottom pocket, a back pocket and a boss on the visible top face all rendered as a plain gray box.

## What Changes

- The diff becomes a 3D geometric diff on the new part's own faces: red where the part lost volume against the previous version, green where it gained volume, gray where nothing changed.
- `diff_models.py --png` writes one sheet with the previous version, the new part with coloured faces, and a close-up, from two opposite directions. Coloured faces hidden behind the part show through it.
- `diff_models.py --glb` saves the coloured part as a 3D file the user can rotate in any glTF viewer.
- Differences that come only from re-meshing curved faces are not coloured.
- When the volume comparison is impossible (open mesh, failed boolean), the sheet still shows the previous and the new version, uncoloured.
- New command `part_diff.py`, run at every stage checkpoint and, with `--accept`, in place of the `script_history.py mark accepted` call. It compares the part with the version the user was last shown, writes `preview/<name>_diff.png` and `.glb`, and keeps the new geometry as the next "previous".
- The user sees the diff at each stage checkpoint, when a finished part is accepted, and after every later round that changed it (design-approval change, dimension edit, kept gate fix, post-delivery correction).
- `/cq-design:edit` shows the diff in its report, also when the edit was rejected and the input was delivered unchanged.
- The direct matplotlib dependency is dropped: `diff_models.py` was its only user. (It stays installed, because `vtk`, which CadQuery needs, depends on it.)

Non-goals: a built-in 3D viewer, a source or parameter text diff, comparing assemblies, aligning models in different frames, and a separate diff for each audit retry (the user sees their combined effect at acceptance).

## Capabilities

### New Capabilities

- `part-geometry-diff`: keeps the geometry of each part as the user last saw it and shows what a stage or round changed against it.

### Modified Capabilities

- `model-diff`: the preview image becomes a sheet with the new part's faces coloured by lost or gained volume, showing hidden changes, ignoring re-meshing noise, and falling back to an uncoloured comparison; adds the 3D file.
- `progressive-build`: a stage checkpoint also shows what the stage changed.
- `step-edit-command`: the diff is shown to the user in the report, for delivered and rejected edits.
- `quality-gate-fix-policy`: acceptance and kept gate rounds go through `part_diff.py --accept` instead of a bare `mark accepted`.

## Impact

- Code: `src/diff_models.py` (renderer replaced, `--glb` added), new `src/part_diff.py`, `src/skill_permissions.json` (`diff_models.py` is missing there today, so the edit command prompts for it).
- Prompts: `skill/phase3_build.md`, `skill/phase4_deliver.md`, `commands/edit.md`. The builder prompt does not change.
- Docs: `reference/scripts.md`, `FILES.md`, `README.md`, `SYMBOLS.md`.
- Dependencies: the direct `matplotlib` entry removed from `pyproject.toml`, `uv.lock` and `src/project_template/pyproject.toml`. None added.
- New project files: `build/diff_baseline/<name>.stl`, `preview/<name>_diff.png`, `preview/<name>_diff.glb`.
- `diff_models.py` keeps its JSON keys and exit codes and gains one key, `glb`; `run_cadquery_model.py` is untouched.
- ClawdCAD is GPL-3.0 and this repo is PolyForm Noncommercial: ideas only, no code is copied.
