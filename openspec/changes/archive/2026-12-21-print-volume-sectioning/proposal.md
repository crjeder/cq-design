# Proposal

## Why

The printer profile declares `build_volume_mm`, and the quality gate fails a part only after
it is built and posed (`build_volume_exceeded`). A part larger than the bed is therefore
discovered late, after the builder has written the script, and the fix is a rebuild. The
planning phase already decides how a model is decomposed into parts and how they join, so
it is the place to cut an oversize object into sections that each fit the print volume.

## What Changes

- The planner checks every part's dimensions against the profile's `build_volume_mm` before
  the plan is written. A part that fits no axis-aligned orientation of the volume is oversize.
- The planner splits each oversize part into sections, each a separate `parts[]` entry whose
  dimensions fit the volume, joined by existing joint blocks (dowel, finger, dovetail,
  tenon) placed on the cut faces.
- `plan.py validate` rejects an oversize part, naming the part, its dimensions and the
  volume, when a `profile.json` with `build_volume_mm` sits beside the plan. Without a
  profile, validation skips the check.
- The planning prompt gets a numbered rule telling the planner to split oversize parts,
  to place each cut where the joint can carry the load, and to record the cut planes and the
  assembly order in `planning_notes`.
- The quality gate's `build_volume_exceeded` check is unchanged; it remains the backstop for
  the posed mesh.

## Capabilities

### New Capabilities

- `print-volume-sectioning`: planning-time fit of parts to the printer's build volume, and
  splitting of oversize parts into jointed sections.

### Modified Capabilities

None.

## Impact

- `src/plan.py`: `validate_plan` gains a build-volume fit check that reads `profile.json`
  beside the plan.
- `prompts/planning.md`: one new numbered rule (sectioning); the rule identifier must stay
  unique (see `planning-phase` spec).
- `tests/test_plan.py`: fit check cases.
- `reference/scripts.md`, `SYMBOLS.md`: updated if a public symbol is added.
- No change to the gate, the builder prompt, the part loop, or the profile schema.
