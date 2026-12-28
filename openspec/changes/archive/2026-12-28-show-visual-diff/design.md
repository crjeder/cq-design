# Design

## Context

See proposal.md - Why. Facts that shape the approach:

- `src/diff_models.py` computes the three boolean parts (`common`, `only_a`, `only_b`) correctly. Only `_render_png` fails: one fixed matplotlib view, opaque common body, depth order by triangle, so even a boss on the visible face is painted over.
- `src/zbuffer.py` already gives per-pixel depth, opposite-angle cameras, a `focus` window and an edge mask. `preview.py` and `render_labeled.py` use it.
- The orchestrator meets every change to a part in one of three places in `skill/phase3_build.md`: a `stage_ready` contract (Part loop, step 3), "Write-backs on acceptance", or the kept-round branch of the quality gate. The last two run `script_history.py mark accepted`.
- A stage is a state of the same `build/<part_id>.py`; the profile stub is its own script, `build/<part_id>_stub.py`.
- Step scripts hold no dimensions; `blocks.Part` reads them from the current `BUILD_PLAN.json`.
- Phase 3 keeps preview images out of the orchestrator's context.

What ClawdCAD offers (read at its `main`, December 2026): it has no geometric A/B diff. `DiffViewer.tsx` is a source diff; `VersionPreview.tsx` recompiles the source of an old commit and shows it in a 3D view next to that source; `parseOFF` carries one colour per face into the 3D view; the runner makes its coloured output a side product whose failure never blocks the main one. Taken from it: colour per face on a 3D mesh, showing the previous version alongside, turning Z-up parts upright for a Y-up viewer, and never letting the visual step block the real one. Not taken: recompiling old source (wrong here, see decision 3) and the Electron/three.js viewer.

## Goals / Non-Goals

**Goals:**
- A diff on which any change above mesh tolerance that leaves a face on the new part can be found, wherever it is.
- One command at every place where the user sees a new state of a part.

**Non-Goals:**
- New geometry algorithms: the booleans and the existing JSON keys stay.
- Faster rasterizing. The cost is accepted, see Risks.
- Using the diff as a check. It informs the user; the gate and auditor are unchanged.

## Decisions

**1. Colour B's own surface, split along A's surface.** The surface of B is assembled from two boolean results that are already computed: faces of `common` that lie on B, and faces of `only_b` that lie on B. The boolean has cut these faces where A's surface crosses them, so no face is half changed.
- From `common`: farther than 0.05 mm from A's surface means the face runs through A's former inside, so red; otherwise gray.
- From `only_b`: farther than 0.05 mm from A's surface means outside A, so green; otherwise gray.
- Faces of either result that do not lie on B (the internal interface between old and new material) are dropped.
- Alternatives: draw `only_a` and `only_b` as solid blocks (the first version of this plan; the user asked for the faces of the object instead, and blocks hide the shape of a new pocket); classify B's original triangles by their centroid (wrong for a large flat face of which only a patch changed, such as a removed boss).

**2. Distances only for faces that are not identical.** "Lies on" and "farther than" use `trimesh.proximity.closest_point` at the face centroid; its `rtree` dependency is already installed. A face whose three corners (rounded to 0.0001 mm) also form a face of the other mesh lies on it by definition and skips the query. In the prototype this cut the queries on a 110k-triangle part from 109740 to 1844, and the run went from over 85 s to 25 s; on the two parts that also finished without the shortcut, the pictures were pixel-identical.
- 0.05 mm is the tessellation tolerance. Without this limit, a tube with a new cross hole showed wide false red and green slabs from re-meshing. With it, only the hole wall was coloured.
- Dropping whole disconnected slivers instead was tried and rejected: slivers touching the real change survive.
- JSON volumes stay unfiltered, so the existing edit checks keep their meaning.

**3. The baseline is a stored mesh, `build/diff_baseline/<name>.stl`.** Re-running `build/history/<stem>/<sha>.py` as ClawdCAD does would build the old script with the new plan values, so a dimension correction would show no change. The assembled `stl/<union_id>.stl` files are also unsuitable: they do not exist before the first export and move when `placement` changes. The step worker's snapshots are builder-only and missing for legacy scripts.

**4. One baseline per script: the version the user was last shown.** Stages, acceptance and later rounds all compare with it and replace it. This gives each diff the plain meaning "since you last looked", makes acceptance silent when nothing changed after the last checkpoint, and folds audit retries into one diff. The baseline key is the script stem, so a reworked stub is compared with the earlier stub and never with the base shape. Alternative: one baseline for stages and one for accepted versions; rejected, it doubles the files and shows the same change twice.
- Gate rounds run the command only when the round is kept. A reverted round leaves the baseline at the accepted version, which is what `restore accepted` brings back.

**5. `part_diff.py [--accept]` replaces the `mark accepted` call instead of adding a second command there.** Order of work: with `--accept`, `script_history.mark(script, "accepted")`; then `export_design_stl(script)`; write that mesh to a temporary STL; `diff_models(baseline, new, png, glb)` into a temporary directory; move the results to `preview/` unless `identical`; move the STL over the baseline. Everything after the mark is caught and reported in `errors`. `preview/` and `build/diff_baseline/` are resolved from the script's path, not the working directory.
- `script_history.py` stays stdlib only, and its `mark` CLI stays for other names.
- The mesh goes through an STL file and `mesh_io.load_mesh` on both sides, because `export_design_stl` returns unmerged vertices, which would never pass the watertight test.
- Alternative: hide the diff in `script_history.mark` for the name `accepted`. Rejected: it makes a fast, stdlib-only tool load CadQuery for one magic name.
- Alternative: let the builder agent make the diff. Rejected: it does not know what the user was last shown.

**6. The sheet.** Two rows (seen from South-East above: elev 25, azim -60; from North-West below: -25, 120) by three columns (Previous, New, Close-up), drawn with `zbuffer`.
- Back faces are culled first, which removes depth ties between coincident faces.
- Hidden changes: rasterize the coloured faces alone, both sides, with the same camera, and blend them at about 40% where they lie behind the main depth buffer.
- The close-up frames the bounding box of the coloured faces, padded by 20% of its diagonal and clipped to the bounds of both models, so it is never a smaller picture than New.
- Alternatives: transparent matplotlib surfaces (still sorts per triangle); picking the best of eight views (eight more renders per sheet, and it can still miss a cavity).

**7. The 3D file is the same coloured mesh.** `trimesh` exports it as `.glb` without a new dependency. It is written as one mesh per class (`unchanged`, `lowered`, `raised`), each with its own non-metallic material, its colour converted to the linear RGB glTF expects. Colours per face would be stored per vertex, which blends them at shared vertices (pink borders in the prototype), and glTF's default material is fully metallic, which looks dark in many viewers. The mesh is turned by -90 degrees about X, because glTF is Y-up. A built-in HTML viewer would need a bundled three.js; the file opens in existing viewers instead.

**8. One overwritten picture and 3D file per script.** `preview/<name>_diff.*` always describes the latest change. Numbered files would need a clean-up rule, and Phase 4 would have to pick among them.

**9. Showing the diff stays in the prompt.** Which tool can display a file depends on the client, so the phase doc says: display the picture inline when the session has a tool for that (for example `SendUserFile`), else give the path; always give the path of the `.glb`. The summary numbers come from the JSON, so the orchestrator does not need to look at the picture.

## Risks / Trade-offs

- [Every stage checkpoint gets one more model run plus the drawing: 1-4 s in the prototype for simple parts, 21 s for 18k and 25 s for 110k triangles, with three running at once] -> It runs once per checkpoint, accepted round and edit iteration, not inside the builder's loop. Columns are drawn at preview size.
- [A removed separate body leaves no face to colour] -> The caption gives the removed volume and points to the Previous column.
- [A removed boss shows only as a flat red patch] -> The Previous column shows the boss itself.
- [A real change under 0.05 mm is not coloured] -> The caption says so and the JSON volumes still show it.
- [A large shell-type stage colours most of the part] -> That is the honest answer; the volumes and the Previous column still help.
- [Red and green are hard to tell apart for some users] -> The Previous column stands beside the New one, and the caption gives both volumes in words. The user asked for these colours.
- [After `phase0/restart`, an old baseline with the same name makes the first checkpoint show a diff to the previous design] -> Harmless and corrected by that same run.
- [The geometry kernel can crash the process] -> The script has just passed, and the mark is written before the geometry is loaded.

## Migration Plan

Projects in progress have no baseline, so the next checkpoint or acceptance stores one and shows nothing; diffs start after it. `script_history.py mark accepted` keeps working for older prompts. `init_permissions.py` adds the new permission entries on its next run. Rollback: restore the two `mark accepted` lines in `skill/phase3_build.md` and drop the checkpoint line; leftover files in `build/diff_baseline/` are unused.
