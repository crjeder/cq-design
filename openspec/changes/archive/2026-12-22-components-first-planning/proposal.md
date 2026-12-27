# Proposal

## Why

For requests with internal components (PCB, battery, connectors), the planner has no instruction to
work from the components outwards: `prompts/planning.md` rule 2 decomposes by printability only, so
the shell can be sized before the things it must hold are placed. (Issue #452, split from #436.)

## What Changes

- Add a planning rule for requests with internal components: list each component and its keep-out
  volume first, place mounts/standoffs and port openings from them, then size shell and lid around
  that envelope.
- The rule records the keep-out volumes in existing plan fields (`planning_notes`, `probes`), so no
  schema or script change is needed.
- Add a rendered-prompt test for the rule text.
- Add an eval case with an internal PCB whose outer dimensions are not stated and must follow from
  the component dimensions.

## Capabilities

### New Capabilities

- `components-first-planning`: how the planner treats requests that have internal components.

### Modified Capabilities

None.

## Impact

`prompts/planning.md`, `tests/test_render_prompt.py`, `evals/cases/` (one new case),
`evals/generate_goldens.py`, `evals/run_evals.py` (`--plugin-dir`), `evals/README.md`. No schema, `src/` or API change. The eval run costs model tokens.
