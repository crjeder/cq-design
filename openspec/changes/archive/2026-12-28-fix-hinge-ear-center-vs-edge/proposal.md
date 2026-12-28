## Why

Issue #503: a hand-rolled hinge ear seated its riser box at the knuckle disc's center
(`PIVOT_Z`, `PIVOT_Y`) instead of its tangent (`PIVOT_Z - KNUCKLE_R`). The union stayed
watertight and bbox-plausible, so only a rendered preview showed the bug. The earlier
fix (archived `2026-09-01-hinge-tangent-seating`) added `cq_verify.verify_seated` and the
advisory `hinge_guard_missing` gate stage. That stage reports a hand-rolled hinge script
with no guard call as a warning only, so a gate run still passes and the defect ships.

## What Changes

- Promote the `hinge_guard_missing` finding from advisory warning to a blocking gate
  error for a hinge-associated union (`kinematics` revolute `moving_union`, or a
  `pin_hinge` joint member) whose script builds raw boolean unions and calls neither
  `verify_seated`, `verify_backed`, nor `pin_hinge`.
- Scripts that call `verify_seated` or `pin_hinge` are unchanged.
- **BREAKING** for existing hand-rolled hinge scripts: they now fail the gate until
  they add a guard call or switch to `pin_hinge`.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `hinge-guard-lint`: the missing-guard finding changes severity from warning to error.

## Impact

- `src/quality_gate.py`: `_run_hinge_guard_stage` and its severity in `_stage_hinge_guard`.
- `tests/` for the quality gate: hinge-guard cases updated to expect a blocking error.
- Not in scope: the BOSL2-style `anchor()`/`place_at()` API and a fused-solid overlap
  detector (both listed in the issue as options; see design.md).
