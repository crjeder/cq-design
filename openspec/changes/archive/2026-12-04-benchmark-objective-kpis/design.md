## Context

`run_evals.py` scores an existing run dir without model calls. Attempts, cost, Chamfer and
per-attempt wall time exist. Missing: end-to-end wall time and printability. Produced
STLs are written in print pose (see CLAUDE.md "Three poses"), so overhang can be measured
directly on them with no rotation.

## Goals / Non-Goals

**Goals:** objective, deterministic KPIs computed from artifacts already in the run dir.
**Non-Goals:** aesthetics, complexity or any LLM/human-judged score; new generation runs;
changing `src/` or the quality gate.

## Decisions

- **Wall time source:** `duration_ms` from `<case>/cost.json` (already captured by
  `--generate` and `cadgenbench_run.py`). Alternative, summing `wall_ms` from attempts, only
  covers part-script runs and ignores planning, so it stays as the existing per-attempt metric.
- **Overhang source:** call `mesh_io.overhang_metrics(mesh, overhang_deg, bridge_max_mm)` on
  each produced STL, sum `overhang_area` (bridges excluded, as in the gate). Thresholds
  come from the case `BUILD_PLAN.json` `constraints`, defaulting to the gate defaults. Reuse
  over a new implementation keeps the KPI identical to what the gate enforces.
- **Baseline comparison:** `cost_ratio = cost_usd / baseline_kpi.cost_usd` and
  `wall_ratio = wall_s_total / baseline_kpi.active_wall_s`; null if either side is absent.
  Ratios only, no pass/fail threshold.
- Null-when-absent everywhere, matching the existing efficiency metrics, so old run dirs
  still score.

## Risks / Trade-offs

- Produced STL for cases with `design_intent: "cad"` is in build pose, so overhang is not a
  print KPI there -> report null when the plan has `design_intent: "cad"`.
- `duration_ms` includes user-free but retry/idle time of `claude -p`; fine as a coarse KPI.
