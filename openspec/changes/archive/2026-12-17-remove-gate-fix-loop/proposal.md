# Proposal

## Why

`quality_gate.py --fix` starts a cold-context `claude -p` (`_call_claude`), lets it rewrite the part script, and re-runs the checks, for up to `MAX_FIX_ROUNDS` rounds. This breaks three rules of `ARCHITECTURE.md`:

- "Two audits, two owners": checks are programs, never agents. The gate is a check, and here it also hosts an agent.
- "Escalation resumes, never respawns": the builder agent keeps its attempt context; the fixer starts with none (no plan, no renders, no attempt history).
- Checkpoint ownership: a script rewrite and its `ask_user` / audit routing belong to the main session, which reads the finding's `action`. The fixer ignores `action` and fixes every `error`, including `ask_user` and `re_export` findings.

The pipeline already works without it. `skill/phase3_build.md` says "The gate is report-only (never pass `--fix`)" and routes by `action`, resuming the builder for `fix`. Only the standalone use of the gate still reaches the fixer, which is the capability `quality-gate-fix-policy` keeps "so the gate remains usable standalone". That reason does not outweigh a second, unaudited code-writing path inside a program that is supposed to be deterministic.

## What Changes

- **BREAKING**: remove `--fix`, `run_gate(allow_fix=...)`, `MAX_FIX_ROUNDS`, `_render_fix_prompt`, `_call_claude`, `_extract_python`, `_fix_loop_model`, and the fix round in `run_gate`. The gate never writes a part script. A caller passing `--fix` gets argparse's unrecognized-argument error (same policy as the earlier removed `--no-fix`).
- **BREAKING**: remove the `fix_rounds` key from the report (it is always 0 without the fixer). No in-repo reader exists apart from one test.
- Remove the `fix_loop` role from `skill_config.json`, `src/skill_config.default.json`, the cadgenbench `coder` group, and the `models` key list in the specs. A leftover `fix_loop` key in an existing `skill_config.json` is ignored.
- Keep the finding `action` field and its routing. `action: fix` stays: it means "the caller fixes", and the caller is the builder.
- Drop the "once, outside the fix loop" wording from comments and docstrings.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality-gate-fix-policy`: the gate is always report-only; the cold-context fixer requirement is removed.
- `model-routing-config`: no `fix_loop` role; fallback list and the "gate fix loop without a config" scenario updated.
- `cadgenbench-headless-run`: the `coder` group sets `part_author` only.

## Impact

- `src/quality_gate.py`: delete the fix path (~110 lines) and the `--fix` argument; `run_gate` loses the `for fix_round` loop, so the wrapper and geometry stages run once.
- `src/skill_config.default.json`, `skill_config.json`: drop `fix_loop`.
- `evals/cadgenbench_run.py`: `ROLE_GROUPS["coder"]` becomes `["part_author"]`.
- Tests: remove `_fix_loop_model` / `_call_claude` tests and the `allow_fix` regression test in `tests/test_quality_gate.py`; drop `allow_fix=False` arguments in `test_gate_freshness.py`, `test_gate_plan_validation.py`, `test_keep_out_check.py`, `test_plate_clearance_check.py`; remove the `_render_fix_prompt` assertions in the last two; update `tests/test_agents.py` (role list) and `tests/test_cadgenbench_run.py` (`fix_loop` override).
- Docs: `README.md` (`--fix` flag line), `FILES.md`, `reference/scripts.md`, `evals/README.md`, `skill/phase3_build.md` ("never pass `--fix`" becomes a plain statement).
- Callers outside this repo that pass `--fix` break loudly. No new dependencies.
