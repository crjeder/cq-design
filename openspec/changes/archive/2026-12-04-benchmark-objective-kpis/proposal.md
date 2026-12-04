## Why

Issue #448 asks for defined KPIs for tests and benchmarks. The scorecard already covers
iterations (attempts-to-pass), cost and geometric accuracy (Chamfer), but not total wall
time or printability, and nothing says which KPIs are the official set. Subjective KPIs
(aesthetics, complexity) cannot be scored without a model or human judge, so they are out
of scope.

## What Changes

- Define the benchmark KPI set as the objective ones from #448: iterations, cost, wall
  time, geometric accuracy, printability (overhang). Aesthetics and complexity are
  explicitly excluded.
- Add per-case `wall_s_total` (end-to-end generation wall time, from the recorded
  `claude -p` envelope `duration_ms`; null when absent).
- Add per-case `overhang_area_mm2` (unsupported overhang area of the produced print-pose
  STLs, via `mesh_io.overhang_metrics` at the case plan's `overhang_max_deg` /
  `bridge_max_mm`; null when there are no produced meshes).
- Show both in `scorecard.md` / `scorecard.json` and as aggregate means.
- For cases with `baseline_kpi` (`silica-tray`, `cat-step`), report cost and wall time as
  a ratio to the human-in-the-loop baseline.

## Capabilities

### New Capabilities

### Modified Capabilities
- `eval-harness`: the "Eval metrics" requirement gains wall time, overhang area and
  baseline ratios, and states that subjective KPIs are not scored.

## Impact

- `evals/run_evals.py` (scoring + markdown), `evals/README.md`, `openspec/specs/eval-harness`.
- Tests in `tests/` for the eval scorer. No change to the shipped skill or `src/`.
