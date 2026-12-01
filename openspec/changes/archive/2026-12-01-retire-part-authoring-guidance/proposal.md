## Why

The `part-authoring-guidance` spec describes a prompt that no longer exists. It governs a
`PARAMETERS` block, flat `from blocks import ...` imports, `cq_verify` guard placement, and
a hand-written `pin_hinge` call. `prompts/part.md` now authors a part as a step list over
one `Part` (`select` / `resize` / `place` / `result`), with no dimensions in the script and
no raw CadQuery. Contract rules are enforced by step checks, not by prose. The spec is
superseded and misleads anyone reading it as current behavior.

## What Changes

- Remove the `part-authoring-guidance` capability (all 7 requirements).
- No code or prompt changes: `prompts/part.md` and `skill/phase3_build.md` already reflect
  the step-list contract.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `part-authoring-guidance`: all requirements removed; the spec file is deleted on archive.

## Impact

- `openspec/specs/part-authoring-guidance/` is removed at archive time.
- No inbound references exist outside already-archived changes.
