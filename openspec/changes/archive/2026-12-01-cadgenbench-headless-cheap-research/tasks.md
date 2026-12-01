## 1. Runner overrides

- [x] 1.1 `evals/cadgenbench_run.py`: `--model`, `--role-model ROLE=ID` (validate ROLE against default config keys), `--allow-web`; thread through `generate` / `run_fixture`
- [x] 1.1a `ROLE_GROUPS` table and `--planner-model` / `--coder-model` / `--validator-model` / `--research-model`; apply groups, then `--role-model`
- [x] 1.2 `run_fixture`: write work-dir `skill_config.json` with role overrides applied; add web tools to `--allowedTools` when `--allow-web`, print the comparability warning
- [x] 1.3 `main`: write `<run>/run_config.json`; print summed `total_cost_usd` from `_work/*/cost.json`

## 2. Tests

- [x] 2.1 `tests/test_cadgenbench_run.py`: override applied to work-dir config and repo config untouched; unknown role rejected; group expansion and explicit-role precedence; web tools absent by default and present with `--allow-web`; cost sum scenario
- [x] 2.2 `tests/test_render_prompt.py`: `research` and `sourcing` with a Haiku id give `agent_model` `haiku`

## 3. Docs

- [x] 3.1 `evals/README.md`: new flags (including the four group shorthands) in the `cadgenbench_run.py` row
