# Tasks

## 1. Check

- [x] 1.1 Add `check_interface_pairs` in `src/plan.py` next to `check_shared_interfaces` (reuse `_linked_part_pairs`' joint data) and print it in `_cmd_validate` as "Interface-pair findings (N, advisory)"; verify with task 1.2's tests
- [x] 1.2 Add tests in `tests/test_plan.py`, one per spec scenario, including exit code 0 with a finding; verify `uv run pytest tests/test_plan.py` passes
- [x] 1.3 Add the contract sentence to the `src/plan.py` row in `reference/scripts.md` and run `uv run python src/gen_symbols.py`; verify `SYMBOLS.md` lists the function

## 2. Integration

- [x] 2.1 Run `plan.py validate` on every `evals/cases/**/BUILD_PLAN.json`; verify no new interface-pair finding
- [x] 2.2 Verify `uv run ruff check src tests evals`, `uv run ruff format --check src tests evals`, `uv run vulture` and `uv run pylint src` pass
