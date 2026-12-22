# Proposal

## Why

Issue #486 asks for a build-volume check in the plan, design and acceptance phases. Plan
validation and the quality gate already have one, but a project seeded by `init` has no
`build_volume_mm`, so neither runs. And acceptance statements are checked part by part, so
once an oversize object is split into sections, its overall size and part count fail.

## What Changes

- `src/profile.default.json` gains `build_volume_mm` 270 x 270 x 270 (Snapmaker U1, the
  printer the file already names). Existing `profile.json` files are not touched.
- An `acceptance_bindings` entry gains an optional `sections` list: the other parts that,
  together with `part`, make up one object.
- The quality gate measures a sectioned `extent` statement on the combined bounding box of
  the sections' assembled-pose STLs.
- `part_count` counts a sectioned object once.
- Already done, no work: the issue's first item. `plan.py validate` rejects oversize parts
  and planning rule 19 tells the planner to split them (commit 495addd).

## Capabilities

### New Capabilities

### Modified Capabilities
- `printer-profile-config`: the default profile declares a build volume.
- `oracle-acceptance`: sectioned objects are measured assembled and counted once.
- `print-volume-sectioning`: a split object may also be declared in a binding's `sections`.

## Impact

- `src/profile.default.json`, `src/build_plan_schema.json`, `src/oracle.py`, `src/plan.py`,
  `src/quality_gate.py`, `prompts/planning.md`, their tests, `reference/scripts.md`.
- Newly seeded projects start failing oversize parts at plan validation and at the gate.
