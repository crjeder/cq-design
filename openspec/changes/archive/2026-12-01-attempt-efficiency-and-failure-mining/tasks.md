## 1. Attempt timing fields (#349 a, c)

- [x] 1.1 `src/log.py` `validate_attempt`: accept optional `wall_ms` / `cadquery_import_ms`, reject non-int (bool counts as non-int), same pattern as `step_runs`
- [x] 1.2 `src/log.py` `record_attempt`: add keyword args `wall_ms=None, cadquery_import_ms=None`, store when not None
- [x] 1.3 `src/run_model_shim.py`: time `import cadquery` before `runpy.run_path`, write `shim_timing.json` to cwd
- [x] 1.4 `src/run_cadquery_model.py`: record start in `main()`, read `shim_timing.json` from the run dir after the subprocess (into a module-level dict), pass `wall_ms` and `cadquery_import_ms` to `record_attempt` in `_emit`
- [x] 1.5 `tests/test_log.py`: old record validates, new fields validate, `wall_ms: "5s"` and `wall_ms: True` rejected; one wrapper `--attempts-log` run writes int `wall_ms` and `cadquery_import_ms`

## 2. Tool-call log (#349 b)

- [x] 2.1 `src/log.py`: add `timed_cli(tool, main)` (byte-counting stdout proxy, try/finally, build-dir resolution, part_id from first `.py`/`.stl`/`.step` argv, fail-open append to `build/tool_calls.jsonl`)
- [x] 2.2 Call it at `__main__` in `render_preview.py`, `quality_gate.py`, and each `src/*_check.py` except `install_check.py`
- [x] 2.3 `tests/test_log.py`: a dummy `main` that prints and `sys.exit(1)`s is logged with correct `payload_bytes` and exit code kept; no `build/` writes nothing

## 3. Scorecard efficiency metrics (#349 d)

- [x] 3.1 `evals/run_evals.py`: split `read_attempt_records` (raw) out of `read_attempts` (folded); add `read_tool_calls`
- [x] 3.2 `attempt_metrics` (or a sibling called from `score_case`): `mean_wall_s_per_attempt`, `tool_ms`, `render_count`, null when absent
- [x] 3.3 `render_markdown`: add `wall s/attempt` and `renders` columns, `n/a` for null
- [x] 3.4 `tests/test_run_evals.py`: metrics with the fields (spec numbers) and without (all null, other metrics unchanged, markdown shows `n/a`)

## 4. Attempt stats command (#350 a)

- [x] 4.1 `src/log.py`: `attempt_stats(paths) -> dict` over raw records per `(file, part_id)`, and `attempt stats <path>... [--top N]` subcommand printing JSON
- [x] 4.2 `tests/test_log.py`: the three spec scenarios (one log, directory of two cases, `--top 1`)
- [x] 4.3 Run `python src/log.py attempt stats evals/runs build/eval_run` (main checkout paths) and save the output in the change dir as `stats.json`

## 5. Facts or lint rules from the counts (#350 b, c)

Outcome (2026-12-01): six types met the threshold (see `stats.json`); none is lint-able (all are geometry/runtime results) and the logs hold only the type, mostly from July-September runs predating the step-list contract, so no fact line could be traced to a cause. Block not added; 5.2-5.4 skipped by decision, stats recorded in `stats.json` and the PR.

- [x] 5.1 From `stats.json`, list types with `count >= 3` and `parts >= 2`; for each, decide lint vs. fact (lint only when an AST check flags it without false positives on the eval corpus scripts)
- [x] 5.2 Add each lint-able class as a `script_lint.py` rule with a test in `tests/test_script_lint.py`
- [x] 5.3 Add the remaining classes as one line each under "### Run environment facts" before "### Contract rules" in `prompts/part.md`, each followed by `<!-- <type>: <count> fails / <parts> parts, <date> -->`
- [x] 5.4 `tests/test_render_prompt.py`: assert the block renders before "### Contract rules" (skip 5.3/5.4 and note it in the PR if no class meets the threshold)

## 6. Docs

- [x] 6.1 `reference/scripts.md`: new attempt fields, `tool_calls.jsonl` shape, `attempt stats` contract
- [x] 6.2 `evals/README.md`: new scorecard columns; `FILES.md` unchanged unless a file is added
- [x] 6.3 Remove the two sections (failure-mode section replaced by a re-run note) from `documentation/todo-evals-telemetry.md`
- [x] 6.4 `uv run pytest tests/test_log.py tests/test_run_evals.py tests/test_render_prompt.py tests/test_script_lint.py` and `uv run ruff check src evals tests`
