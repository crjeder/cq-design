## Context

See proposal.md - Why. `_run_hinge_guard_stage` in `src/quality_gate.py` already detects
hinge-associated unions and the absence of a guard call. Its only defect for #503 is
severity: the finding is advisory, so the gate passes.

## Goals / Non-Goals

- Goal: a hand-rolled hinge script without a guard call cannot pass the gate.
- Non-goal: verifying the seated geometry of the built solid. The union is fused by
  the time the gate sees it, so the riser and knuckle cannot be separated there.
- Non-goal: the `anchor()`/`place_at()` attachable API from issue #503. It is a larger
  block-library change and is not needed to block the reported defect.

## Decisions

- Reuse the existing presence check and change only its severity. Alternative: a
  fused-solid overlap ratio (from the issue). Rejected for now: legitimately embedded
  pins trip it, and it needs a tuned threshold.
- Keep the AST-presence rule. Limitation: a script can call `verify_seated` with wrong
  arguments and still pass. Accepted; `verify_seated` itself raises on a center seat
  when it runs.

## Risks / Trade-offs

- [Existing hand-rolled hinge scripts start failing the gate] → Intended. They add a
  guard or use `pin_hinge`; the error message names the union.

## Migration Plan

Land with the test update. Rollback: revert the severity change.

## Open Questions

- Confirm the blocking severity is wanted for all hinge-associated unions. Resolve before apply.
