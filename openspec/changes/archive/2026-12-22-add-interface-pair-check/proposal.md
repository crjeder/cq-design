# Proposal

## Why

`interfaces[]` entries sit on one part each, so a plan can declare a snap hook with no socket, or a mating pair with no fit clearance, and `plan.py validate` says nothing. `check_shared_interfaces` only catches a repeated name or coincident round positions. Follow-up A of issue #436.

## What Changes

- `plan.py validate` prints a new advisory section when a mating-dock interface has no counterpart on another part.
- It also reports a dock pair where neither side carries `clearance_mm`.
- Warning only: the exit code and `validate_plan` errors do not change.
- Dock pairs, confirmed against `prompts/planning.md` rule 5 and the block inventory: `snap_hook`/`snap_socket`, `pin`/`socket`, `mortise`/`tenon`, `dovetail`/`dovetail`, `finger`/`finger`, `face_mount`/`face_mount`.
- Silent for single-part plans (a dock there mates with a bought or existing item) and for parts named in a `joints` entry.

## Capabilities

### New Capabilities
- `interface-pair-check`: advisory plan validation that each mating-dock interface has a counterpart and a fit clearance.

### Modified Capabilities

## Impact

`src/plan.py`, `tests/test_plan.py`, `reference/scripts.md`, `SYMBOLS.md`. No schema, prompt, or dependency change.
