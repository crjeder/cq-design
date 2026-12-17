# Design

## Context

`run_gate` wraps its wrapper-DFM and geometry stages in `for fix_round in range(MAX_FIX_ROUNDS + 1)`. With `allow_fix=False` (the only mode the pipeline uses) the loop body runs once and breaks. All later stages (kinematic, plate clearance, keep-out, interference, oracle, probes, advisors) already run once, after the loop, "outside the fix loop".

Phase 3 already implements the repair path the gate should leave to the caller: route each finding by `action`, resume the builder with the finding, re-audit, re-export, re-run the gate with `--previous`, read `delta`, restore `accepted` on regression, cap at 2 rounds. The fixer duplicates the repair step without any of that machinery.

## Goals / Non-Goals

**Goals:**
- The gate is a pure checker: it reads scripts and plans, writes only its report.
- Remove the only `claude -p` call from the deterministic `src/` programs run in the pipeline path.

**Non-Goals:**
- Splitting `quality_gate.py` into a stage registry (separate change; this one makes it easier by deleting the loop first).
- Changing finding `type`s, `action` routing or the `--previous` / `delta` contract.
- Providing a replacement standalone fixer.

## Decisions

- **Remove, not deprecate.** The flag is documented as opt-in and unused by the pipeline, so a deprecation period only keeps the code. Argparse rejects `--fix` with a clear error, the same policy the spec applies to the earlier `--no-fix`.
- **Drop the `fix_rounds` key.** The report's keys are `passed`, `issues`, `print_recipe`, plus `delta` with `--previous`. A constant `0` would keep a contract key that means nothing. Alternative: keep it at 0 for old parsers. Rejected: the only reader in the repo is one test, and a stale key hides the removal from outside callers.
- **Remove the `fix_loop` model role.** It exists only for `_call_claude`. Old `skill_config.json` files keep working because unknown keys under `models` are not validated by the readers (to be confirmed in task 1.3).
- **Keep `action: fix`.** Renaming it (for example to `builder_fix`) would touch every finding consumer and the Phase 3 routing text for no behavior gain.
- **Keep the `for` loop out entirely.** Do not leave a one-iteration loop behind; the stages run in sequence, which also removes the `fix_round` bookkeeping.

## Risks / Trade-offs

- [A standalone user loses the one-command auto-fix] -> They keep the report and the per-finding `hint`; the skill pipeline stays the supported repair path. Stated in the README line that replaces `--fix`.
- [Removing the loop changes the structure of a 211-line function] -> Pure deletion of the guarded block and de-indentation; the existing gate tests (`test_quality_gate.py`, `test_gate_*`) cover the report and run unchanged except for the removed `allow_fix` argument.
- [A scripted caller in another repo passes `--fix`] -> Fails loudly with exit 2 (argparse), not silently.

## Migration Plan

One change, no data migration. Existing `skill_config.json` files keep a harmless `fix_loop` entry until the user removes it.
