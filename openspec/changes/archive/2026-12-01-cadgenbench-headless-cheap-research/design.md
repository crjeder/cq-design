## Context

`run_fixture` builds the `claude -p` command with module constant `MODEL` and copies
`SKILL_CONFIG_SRC` into the work dir. `render_prompt.py` reads `./skill_config.json`
(`log.role_model`) and already maps any id to an Agent alias (`haiku` included), so no
`src/` change is needed to run a role on Haiku; only the runner needs to inject config.

## Goals / Non-Goals

**Goals:** cheap, repeatable benchmark runs without editing shared config; tell the
user what config a run used and what it cost.
**Non-Goals:** changing shipped defaults; measuring Haiku quality; a non-`claude` (API)
driver; new quality gates.

## Decisions

- **Overrides rewrite the work-dir copy, not the repo file.** Load `SKILL_CONFIG_SRC`,
  update `models[role]`, dump to `work_dir/skill_config.json`. Alternative (env var read
  by `role_model`) touches `src/` and every consumer; rejected.
- **Group shorthands expand to roles in a fixed table** (`ROLE_GROUPS` in the runner):
  planner -> planner; coder -> part_author, fix_loop; validator -> auditor, oracle;
  research -> sourcing, research. Applied first, then `--role-model`, so the specific
  flag wins. Alternative (new keys in `skill_config.json`) changes the config schema and
  every reader; rejected.
- **Role names validated against the default config's `models` keys**, id not validated
  (the CLI reports bad ids). Unknown role = argparse error before any spend.
- **`--model` defaults to `MODEL`**, keeping the pin that fixed the Sonnet-by-default
  regression.
- **Web tools opt-in.** Default allowlist unchanged. With `--allow-web` the run is not
  comparable to a leaderboard submission using public inputs only; `run_config.json`
  records `allow_web` and the runner prints a warning.
- **Cost summary reads `cost.json`** already written per fixture; no new data source.

## Risks / Trade-offs

- Haiku research may return worse dimension tables -> the planner still validates; run
  a `--fixtures` subset first and compare `proxy_scores.json`.
- Web-enabled runs can leak ground truth -> off by default, recorded, warned.
