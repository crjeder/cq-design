# Tasks

## 1. Planning rule

- [x] 1.1 Add rule `2b` to `prompts/planning.md`: for internal components, (1) list components and
      keep-out volumes in `planning_notes` (dimensions per rule 1), (2) place standoffs/mounts and
      `clearance_opening`/`port_cutout` interfaces from them, (3) size shell and lid around the
      envelope, plus an `empty_at` probe in each keep-out on every part that could intrude. Extend
      the rule 0 list of what `planning_notes` may hold (b) if the wording does not already cover it.
      Verify with 1.2.
- [x] 1.2 In `tests/test_render_prompt.py`, assert the rule text in the rendered planning prompt;
      `uv run pytest tests/test_render_prompt.py` passes.

## 2. Eval case

- [x] 2.1 Add `evals/cases/pcb-enclosure/` (`request.md`, `case.json` with `tolerance_mm: 0.5`,
      `BUILD_PLAN.json`). Request: open-top body, PCB 60 x 40 x 1.6, four M3 standoffs 5 mm high,
      6 mm OD, 2.5 mm hole, centers 3.5 mm in from the PCB edges; tallest component 12 mm above the
      PCB; 1 mm clearance to the walls and above; walls and floor 2 mm; a 10 x 4 USB opening centered
      in one short wall with its bottom at the PCB top face. No outer dimensions (expected
      66 x 46 x 21.6). Verify `uv run pytest tests/test_render_prompt.py` passes.
- [x] 2.2 Add the golden builder to `evals/generate_goldens.py`, run it for `pcb-enclosure`, and
      verify the golden bbox is 66 x 46 x 21.6 and `plan.py validate` accepts the case plan.
- [x] 2.3 Add a `--plugin-dir` option to `evals/run_evals.py`, passed through to `claude` (as
      `cadgenbench_run.py` does), and document it in `evals/README.md`. Without it `--generate`
      tests the installed plugin, not this change. Verify with a test of the built command.
- [ ] 2.4 Run `uv run python evals/run_evals.py --generate --cases pcb-enclosure --plugin-dir <checkout>
      --run-dir <dir outside .claude/>` (costs tokens; the runner uses
      `--dangerously-skip-permissions`, so get the user's go-ahead first). Verify
      `within_tolerance` is true and the run's plan has the keep-out probe.

## Workflow follow-up

- File an issue for feeding `keep_out_check.py` from the plan (see design.md Non-Goals).
