## Context

`log.record_attempt` appends one base record per `run_cadquery_model.py` result, from
either the PostToolUse hook (main session only) or the wrapper's `--attempts-log` flag
(also sub-agents, see the "hooks skip sub-agent tool calls" memory). `attempt` is a plan
revision, so several validate runs inside one revision share one `(part_id, attempt)`
key, and `fold_attempts` keeps only the last. Step-worker runs go to
`build/<part>.steps.jsonl` and carry only `ok`, no error types.

Real logs exist under `evals/runs/*/` and `build/eval_run/` for mining.

## Goals / Non-Goals

**Goals:**
- Per-attempt wall time and cold OCC import time, recorded where sub-agent runs are seen.
- Per-tool time and payload size for the preview and check CLIs.
- Scorecard columns for wall time and render count that read `n/a` on old logs.
- A stats command whose output decides, per counted class, lint rule vs. prompt fact.

**Non-Goals:**
- Timing step-worker runs or adding error types to `steps.jsonl`.
- Timing from the PostToolUse hook path (it only sees the finished command).
- Changing the `run_cadquery_model.py` JSON contract.
- Any fact line or lint rule not backed by a count from a real log.

## Decisions

**Wall time is the wrapper's own run, not only the shim subprocess.** `main()` takes a
start time and `_emit` computes `wall_ms` from it, so geometry checks and preview render
count too; that is what an attempt costs. The value reaches `record_attempt` through a
module-level dict in `run_cadquery_model.py` rather than a new key in the result JSON,
which keeps the contract unchanged. Alternative (a `timing` result key) rejected: a
contract change for data only telemetry reads.

**Cold import measured in the shim.** `run_model_shim.py` times `import cadquery` before
`runpy.run_path` and writes `{"cadquery_import_ms": n}` to `shim_timing.json` in its cwd
(the wrapper's temp run dir). The wrapper reads it right after the subprocess, before the
temp dir is removed. The script's own `import cadquery` then hits the module cache, so
total run time does not grow.

**One helper for every tool CLI.** `log.timed_cli(tool, main)` replaces `main()` at each
CLI's `if __name__ == "__main__":`. It wraps `sys.stdout` in a byte-counting proxy, runs
`main` in try/finally (a `SystemExit` still records), and appends
`{tool, part_id, ms, payload_bytes, ts}` to `build/tool_calls.jsonl`. `part_id` is the
stem of the first argv path ending `.py`/`.stl`/`.step`, else null. The log dir is
`./build` if it exists, else the nearest `build` parent of that argv path; neither means
no write. Any telemetry exception is swallowed. Alternative (timing inside each CLI)
rejected: ten copies of the same code.

The preview render launched by the wrapper (`--preview`) runs `render_preview.py` as a
subprocess whose script argument lives in `build/`, so it is logged too and counts toward
`render_count`.

**Stats count raw records, not folded ones.** The issue says "over `fold_attempts`
records", but folding keeps only the last validate run of a plan revision, which drops
exactly the failures that were fixed. `attempt stats` reads records in file order per
`(file, part_id)`; for each record with `outcome: "fail"` it counts each distinct error
type once; a fail record directly followed (same file and part) by a pass record marks
its types as `fixed_next`. Output is JSON, sorted by count, `--top N` truncating:
`{"files": n, "records": n, "failed": n, "types": [{"type", "count", "parts",
"fixed_next"}]}`. `parts` counts distinct `(file, part_id)`, so the same part id in two
eval cases counts as two parts.

**Eval metrics use raw records for time, folded for the rest.** `read_attempts` keeps its
folded return; a sibling `read_attempt_records` returns the raw lines.
`mean_wall_s_per_attempt` = sum of raw `wall_ms` / number of folded attempts, `None` when
no record has `wall_ms`. `tool_ms` sums `ms` per tool from `<case>/build/tool_calls.jsonl`;
`render_count` counts `tool == "render_preview"`; both `None` when the file is absent.
`render_markdown` adds `wall s/attempt` and `renders` columns.

**Facts vs. lint is decided per class at implementation time.** The threshold (>= 3
occurrences in >= 2 parts) comes from the issue. A class goes to `script_lint.py` when an
AST check on the script can flag it with no false positives on the eval corpus scripts;
otherwise one line under "### Run environment facts" placed before "### Contract rules",
followed by an HTML comment `<!-- <type>: <count> fails / <parts> parts, <date> -->`.
If no class meets the threshold, the block is not added and the test task is dropped;
the stats output is recorded in the PR instead.

## Risks / Trade-offs

- [Counting stdout wrapper misses bytes written to `sys.__stdout__` or by subprocesses]
  -> acceptable: the CLIs print their JSON through `print`.
- [Eval logs predate typed errors that exist now] -> counts are a lower bound; the fact
  comment carries the date so a later re-run can revise it.
- [Fact lines in the prompt cost tokens on every part] -> at most one line per counted
  class, and lint is preferred where possible.
