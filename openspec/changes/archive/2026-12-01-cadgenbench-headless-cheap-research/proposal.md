## Why

The CADGenBench runner already shells out to `claude -p`, but it hardcodes the driver
model, copies the repo's `skill_config.json` unchanged, and gives the run no web tools.
A benchmark pass therefore cannot be run cheaply: the per-role models (research and
sourcing are already Sonnet) cannot be lowered for a run without editing the shared
config, and when research or sourcing is raised to a web-using run, `WebSearch` and
`WebFetch` are denied by the allowlist, so those sub-agents fail silently.

## What Changes

- `evals/cadgenbench_run.py` gains `--model` (driver model, default stays `MODEL`) and
  repeatable `--role-model ROLE=MODEL` (e.g. `research=claude-haiku-5-5`). Overrides are
  written into each work directory's `skill_config.json`; the repo config is not touched.
- Group shorthands, each expanding to roles: `--planner-model` (planner), `--coder-model`
  (part_author, fix_loop), `--validator-model` (auditor, oracle), `--research-model`
  (sourcing, research). An explicit `--role-model` wins over a group.
- New `--allow-web` flag adds `WebSearch` and `WebFetch` to the allowlist. Off by default:
  the benchmark inputs are public, so sourcing could otherwise fetch the answer.
- The run records the effective driver model and role models in `<run>/run_config.json`
  and prints a total cost line (summed from each fixture's `cost.json`).
- `research` and `sourcing` are documented and tested as valid on a Haiku-tier id; the
  shipped default is unchanged.

## Capabilities

### New Capabilities
- `cadgenbench-headless-run`: the runner's unattended `claude -p` mode: model and
  per-role overrides, web-tool opt-in, run config record, cost summary.

### Modified Capabilities
- `model-routing-config`: research and sourcing roles accept a cheaper-tier id and the
  spawn passes its alias.

## Impact

- `evals/cadgenbench_run.py`, `tests/test_cadgenbench_run.py`, `evals/README.md`
- `reference/scripts.md` / `FILES.md` only if the flag list is tracked there
- No change to `src/` scripts or the shipped `skill_config.default.json`
