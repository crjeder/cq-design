# Tasks

## 1. Remove the fixer from the gate

- [x] 1.1 `src/quality_gate.py`: delete `MAX_FIX_ROUNDS`, `_render_fix_prompt`, `_fix_loop_model`, `_call_claude`, `_extract_python`, the `--fix` argument, the `allow_fix` parameter and the fix round; run the wrapper and geometry stages once; drop `fix_rounds` from the report and both return paths.
- [x] 1.2 Remove the module docstring lines about `--fix` / `claude -p` and the "once, outside the fix loop" wording in stage docstrings and comments.
- [x] 1.3 Check that no reader of `skill_config.json` rejects an unknown `models` key (`render_prompt.py`, `install_check.py`, `init_permissions.py`, `evals/cadgenbench_run.py`).
- [x] 1.4 Keep the `subprocess` import: `_run_wrapper_check` still uses it. Remove other imports that only the fixer used (run `ruff check`).

## 2. Remove the `fix_loop` role

- [x] 2.1 Drop `fix_loop` from `skill_config.json` and `src/skill_config.default.json`.
- [x] 2.2 `evals/cadgenbench_run.py`: `ROLE_GROUPS["coder"] = ["part_author"]`.

## 3. Tests

- [x] 3.1 `tests/test_quality_gate.py`: remove the `_fix_loop_model` and `_call_claude` tests and `test_default_run_gate_reports_without_fixing`; add a test that the CLI rejects `--fix` and that a run leaves the script byte-identical.
- [x] 3.2 Drop `allow_fix=False` in `test_gate_freshness.py`, `test_gate_plan_validation.py`, `test_keep_out_check.py`, `test_plate_clearance_check.py`; remove the `_render_fix_prompt` assertions in the last two (keep the `keep_out_violation` / plate-clearance finding assertions).
- [x] 3.3 `tests/test_agents.py`: remove `fix_loop` from the expected role keys. `tests/test_cadgenbench_run.py`: replace the `fix_loop` override with another role.
- [x] 3.4 Run `uv run pytest tests/` (full suite) and `uv run ruff check src tests`.

## 4. Docs and specs

- [x] 4.1 `README.md` (quality_gate flags line), `FILES.md` (`quality_gate.py` line, `skill_config.default.json` line), `reference/scripts.md` (gate entry, report keys), `evals/README.md` (group shorthands).
- [x] 4.2 `skill/phase3_build.md`: replace "(never pass `--fix`)" with "the gate only reports".
- [x] 4.3 `ARCHITECTURE.md`: note that the gate holds no agent; the fixer is gone.
- [x] 4.4 Archive the change so the spec deltas are merged into `openspec/specs/`.
