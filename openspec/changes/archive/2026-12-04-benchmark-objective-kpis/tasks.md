## 1. Scoring

- [x] 1.1 In `evals/run_evals.py`, add `wall_s_total` read from `<case>/cost.json` `duration_ms`
- [x] 1.2 Add `overhang_area_mm2` via `mesh_io.overhang_metrics` over produced STLs (null for `design_intent: "cad"` or no STLs)
- [x] 1.3 Add `cost_ratio` / `wall_ratio` from `case.json` `baseline_kpi`
- [x] 1.4 Add the three columns and aggregate means to `scorecard.json` and `scorecard.md`

## 2. Tests and docs

- [x] 2.1 Tests in `tests/` for each scenario (duration present/absent, flat vs overhanging mesh, cad intent, ratio)
- [x] 2.2 Update `evals/README.md` run_evals row with the new KPIs and the no-subjective-KPI note
- [ ] 2.3 Regenerate `evals/baseline/scorecard.*` if the baseline run dir is available
