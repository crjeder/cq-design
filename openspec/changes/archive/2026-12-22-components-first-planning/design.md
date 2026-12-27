# Design

## Context

The issue asks to verify how `keep_out_check.py` is fed before deciding more than a prompt rule.
Verified:

- The check reads `keep_out__<part>__<zone>.stl`, written by `write_assembly` from a part script's
  `result["keep_out"]`.
- Part scripts are step scripts ending in `result = part.result()`, raw CadQuery is forbidden
  (`prompts/part.md` rules 3-4), and `Part.result()` returns only unions.
- No prompt or plan field mentions keep-out zones.

So the pipeline as it stands never feeds the check. A planner rule alone cannot change that.

## Goals / Non-Goals

**Goals:** the planner derives the shell from the components; keep-outs are enforced by something
that already runs.

**Non-Goals:** feeding `keep_out_check.py` (needs a plan field and a `Part` API change; file as a
follow-up issue). No new schema field, block or component library.

## Decisions

- **Prompt rule only**, as the issue scopes it. The ordering is judgment.
- **Enforce keep-outs with `probes[]` `empty_at` points** (rule 17 mechanism). They are already
  checked at every build step and by the gate. Alternative: feed `keep_out_check.py` now; rejected
  as a larger code change the issue defers. Alternative: notes only; rejected, nothing would check it.
- **Rule placement:** as rule `2b` next to decomposition, so no existing rule number moves
  (other text refers to rules by number).
- **`run_evals.py --plugin-dir`**: `--generate` otherwise runs the installed plugin, so the eval
  could not exercise the new rule. Alternative: reinstall the plugin by hand; rejected as easy to
  forget.
- **Eval case is a single open-top body**, not body plus lid: lid fit style is free choice and would
  make the golden mesh ambiguous. Tolerance 0.5 mm Chamfer, so a 2 mm sizing error fails.

## Risks / Trade-offs

- Point probes sample the keep-out volume; an intrusion between points passes. Mitigation: the
  follow-up that feeds the whole-model check.
- The eval passes by chance or fails on model variance. Mitigation: the request states every input,
  so the outer size has one answer.
