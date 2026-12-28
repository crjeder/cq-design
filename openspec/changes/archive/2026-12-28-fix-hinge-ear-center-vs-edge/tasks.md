## 1. Gate severity

- [x] 1.1 Change the `hinge_guard_missing` finding in `_run_hinge_guard_stage` / `_stage_hinge_guard` (`src/quality_gate.py`) from warning to error. Verify: `uv run pytest tests/` hinge-guard cases fail before the change and pass after.
- [x] 1.2 Add a gate test: a revolute-hinge script with no guard call yields a blocking `hinge_guard_missing` error. Verify: the new test passes and the gate reports a non-passing result.
- [x] 1.3 Confirm the scenarios "guard call present" and "pin_hinge block" stay silent. Verify: existing tests for those cases still pass unchanged.

## 2. Verification

- [x] 2.1 Run `uv run ruff check src tests` and `uv run ruff format --check src tests`. Verify: both exit 0.
- [x] 2.2 Run `uv run python src/gen_symbols.py` only if a public symbol was added or renamed (none expected). Verify: no diff in SYMBOLS.md, or the refreshed file is committed with the change.

## Workflow follow-up

- Archive the change after the tasks are done.
