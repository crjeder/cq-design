# Proposal

## Why

The whole-model checks (kinematic, plate clearance, keep-out, assembly interference) and
`toolpath_speed` read assembled-pose meshes that a separate command wrote to disk:
`write_assembly.py` writes `stl/<union>.stl`, `stl/keep_out__*.stl` and
`stl/export_manifest.json`, then `quality_gate.py --stl-dir stl` loads them back. The files
exist only as a hand-off, and they bring a manifest plus staleness logic (`stale_artifact`,
`pose_stale_ids`) to detect that the hand-off went out of date. `write_assembly.assemble()`
already returns the posed solids in memory, so the hand-off can go.

## What Changes

- Whole-model checks take `meshes: dict[union_id, Trimesh]` (and zone meshes) instead of `stl_dir`.
- `quality_gate` calls `assemble()` once per run and tessellates in memory.
- Remove the `export_manifest.json` write and read, `stale_artifact` for these checks, and `pose_stale_ids`.
- **BREAKING**: remove the `phase3/assembly_written` milestone, the "Write assembly" step in `skill/phase3_build.md`, and the `write_assembly.py` CLI (keep `assemble`/`write_assembly` functions as needed by `deliverables`).
- Decide how mid-pipeline builds that already journaled `assembly_written` resume (treat the line as ignorable).

## Capabilities

### Modified Capabilities
- To be fixed during spec drafting; known touch points: `build-artifact-freshness`, `kinematic-range-validation`, `print-pose-finishing`, `model-export`, `pipeline-state-machine`, `quality-gate-fix-policy`, `assembly-phase`, `assembly-interference-validation`, `build-journal`.

## Impact

- `quality_gate` imports CadQuery and runs every part script in-process; today only the wrapper subprocess does, which provides OCC-crash and timeout isolation. Decide: in-process, or a spawned worker that returns meshes over a pipe (no files).
- Depends on `remove-code-only-clis` (the checks lose their CLIs first, so only function signatures change here).
- Docs: `skill/phase3_build.md`, `skill/resume.md`, `reference/scripts.md`, `FILES.md`, `CLAUDE.md`.
