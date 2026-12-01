## Why

`build/attempts.jsonl` says whether an attempt passed and which typed errors it hit, but
not where the time went, and nothing aggregates the error types across runs. Without
time data the scorecard cannot show what an attempt costs in wall clock or renders
(issue #349), and without failure counts the environment facts in the part prompt are
guesses rather than traced to counted failures (issue #350).

## What Changes

- Attempt records gain two OPTIONAL fields: `wall_ms` (the `run_cadquery_model.py` run)
  and `cadquery_import_ms` (cold `import cadquery` timed in `run_model_shim.py`). Only the
  wrapper's `--attempts-log` path writes them; the PostToolUse hook path leaves them out.
  Old records stay valid; a non-int value is rejected.
- New `build/tool_calls.jsonl`: `render_preview.py`, `quality_gate.py` and the
  `*_check.py` CLIs append `{tool, part_id, ms, payload_bytes, ts}` per call, through one
  shared helper in `log.py`. Fail-open: no `build/` dir means nothing is written.
- `evals/run_evals.py` adds `mean_wall_s_per_attempt`, `tool_ms` (per-tool totals) and
  `render_count` per case, and shows wall time and render count in the markdown
  scorecard; `n/a` when the data is absent, so pre-change logs still score.
- New `python src/log.py attempt stats <path>... [--top N]`: per error type, the count of
  failed records, the number of distinct parts, and how often it was the last failure
  before a pass. A directory argument expands to every `attempts.jsonl` under it, so it
  runs on an eval run dir.
- From the stats over the existing eval run logs: each error type with >= 3 occurrences
  in >= 2 parts becomes a `script_lint.py` rule when lint can catch it deterministically,
  otherwise one line in a new "Run environment facts" block before "### Contract rules"
  in `prompts/part.md`, each line tagged with its count and date.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `attempt-telemetry`: optional timing fields on attempt records; the tool-call log; the
  `attempt stats` command.
- `eval-harness`: efficiency metrics (wall time per attempt, per-tool time, render count)
  in the scorecard.
- `part-authoring-guidance`: a "Run environment facts" block in the part prompt whose
  lines each trace to a counted failure class.

## Impact

- `src/log.py` (validation, `record_attempt` kwargs, `record_tool_call` / `timed_cli`
  helper, `attempt stats` subcommand), `src/run_cadquery_model.py`,
  `src/run_model_shim.py`, `src/render_preview.py`, `src/quality_gate.py`, the
  `src/*_check.py` CLIs (one line each at `__main__`).
- `evals/run_evals.py` (`read_attempts`, `attempt_metrics`, `render_markdown`).
- `prompts/part.md`, possibly `src/script_lint.py` (depends on the counts).
- Tests: `tests/test_log.py`, `tests/test_run_evals.py`, `tests/test_render_prompt.py`.
- Docs: `reference/scripts.md` (log.py contract, tool_calls.jsonl), `evals/README.md`.
- The run_cadquery_model JSON contract is unchanged.
