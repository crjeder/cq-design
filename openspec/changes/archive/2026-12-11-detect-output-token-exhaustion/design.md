# Design

## Context

Three call sites run `claude -p`: `evals/cadgenbench_run.py` and `evals/run_evals.py`
(`--output-format json`, envelope parsed, `cost.json` written) and `evals/audit_eval.py`
(envelope parsed, `is_error` only). `src/quality_gate.py::_call_claude` reads plain stdout.
Nothing in the repo records which envelope field marks output-token exhaustion; no sample
envelope with that outcome exists in the tree.

## Goals / Non-Goals

**Goals:** a truncated run is reported as such, with the envelope field and value as the source.

**Non-Goals:** raising the output limit, retrying, or splitting prompts; interactive
(non-`-p`) sessions; changing scoring weights.

## Decisions

1. **Verify the signal first (task 1).** Force a low output limit in a throwaway `claude -p`
   call and record the real envelope (`subtype`, `stop_reason`, `result`, `is_error`). The
   detector is written against that observed shape, not a guessed one. The matched
   field/value pairs live in one constant tuple so a CLI change is a one-line fix.
2. **One helper, `src/claude_envelope.py::output_token_error(env) -> dict | None`**,
   returning `{"field": ..., "value": ...}`. Both runners import it (they already put `src/`
   on `sys.path`). Alternative, duplicating the check in each runner, rejected: the matching
   rule would drift.
3. **Source in the message** is the envelope field and value, e.g.
   `output token limit reached (envelope subtype="...")`. This is the "meaningful error
   with source" the request asks for.
4. **Not a usage limit.** `cadgenbench_run.run_fixture` returns True only for plan limits
   (which abort the run). A token stop returns False so the batch continues; the fixture is
   marked in `cost.json`.
5. **`audit_eval.py` and `quality_gate.py` left out** unless task 1 shows a signal usable
   there; quality_gate has no envelope, so detection would be string-guessing.

## Risks / Trade-offs

- [The CLI may report the stop differently across versions] -> constant tuple of signals,
  fixture-based unit tests; unknown shapes fall through to the existing `is_error` path.
- [A run may hit the limit in a sub-agent, not the top-level turn] -> top-level envelope
  may not show it; out of scope, recorded as unknown after the spike.
