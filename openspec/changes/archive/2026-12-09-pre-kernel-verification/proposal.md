# Proposal

## Why

Issue #434 asks for geometry-impossible operations to be caught before the OCC call and reported as named diagnostics. `check_fillet`, `check_chamfer` and `check_ligament` already exist in `cq_verify` (archived change `2026-10-18-add-prekernel-predicates`), but no builder script can call them: `prompts/part.md` now requires a step list over `Part` with no raw CadQuery, and `script_lint` rejects `Workplane` calls, so there is no body to pass them. The one place the step pipeline still hands a computed size to the kernel is the print-pose finishing pass (`Part._finish`), where an oversize edge treatment surfaces only as an OCC exception text inside `finishing_probe_failed`.

## What Changes

- Done: `check_cut_depth` and `check_hole_on_face` added to `cq_verify` with typed errors `cut_depth` and `hole_outside_face` registered in `_VERIFY_HINTS` (raw-script flows only).
- Share the adjacent-edge limit rule of `check_fillet` / `check_chamfer` as a function over an explicit edge list.
- The finishing pass checks each plan edge-treatment size against that limit before calling the kernel, and raises `finishing_probe_failed` naming the edge set, the size and the limit.
- Dropped from the earlier plan: prompt guidance in `prompts/part.md`. Its "Construction-time verification" section does not exist, and the step form forbids the calls it would describe.
- Out of scope: cross-kernel verification; a pre-check on `place(op="cut")` (a disjoint or no-op cut is already rejected by the volume check, and a through-cut is legitimate in the step form).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `runtime-boolean-verification`: adds the cut-depth and hole-on-face predicates and registers their typed errors.
- `print-pose-finishing`: adds a pre-kernel size check to the edge-treatment pass.

## Impact

- `src/cq_verify.py`: two new helpers (done); the adjacent-edge limit exposed over an explicit edge list.
- `src/run_cadquery_model.py`: two `_VERIFY_HINTS` entries (done).
- `src/blocks/part.py`: size check in `_finish`.
- `tests/test_cq_verify.py`, `tests/test_run_wrapper.py` (done); `tests/test_step_part.py`: oversize treatment case.
- `FILES.md` (and `reference/scripts.md` if it lists the helpers): updated `cq_verify` description.
- No new dependencies; no JSON contract key changes.
