## ADDED Requirements

### Requirement: Objective KPI set
The scorecard SHALL score only objective, deterministically computable KPIs: iterations
(attempts-to-pass), cost, wall time, geometric accuracy (Chamfer) and printability
(overhang). It SHALL NOT score subjective KPIs such as aesthetics or complexity.

#### Scenario: No subjective fields
- **WHEN** a scorecard is emitted
- **THEN** no per-case field represents aesthetics, complexity or any model- or
  human-judged quality score

### Requirement: Wall time KPI
The scorecard SHALL report per case `wall_s_total`, the `duration_ms` of
`<case>/cost.json` in seconds, and its mean over cases that have it. It SHALL be null when
`cost.json` is absent or has no numeric `duration_ms`, shown `n/a` in the markdown.

#### Scenario: Recorded duration
- **WHEN** a case's `cost.json` has `duration_ms: 90000`
- **THEN** its row has `wall_s_total: 90.0`

#### Scenario: No envelope
- **WHEN** a case has no `cost.json`
- **THEN** `wall_s_total` is null and the other metrics score as before

### Requirement: Printability KPI
The scorecard SHALL report per case `overhang_area_mm2`: the summed `overhang_area` from
`mesh_io.overhang_metrics` over the produced print-pose STLs, using the case plan's
`overhang_max_deg` and `bridge_max_mm`. It SHALL be null when the case has no produced
STLs or its plan has `design_intent: "cad"`.

#### Scenario: Flat plate
- **WHEN** a produced STL has no down-facing face above the overhang threshold
- **THEN** `overhang_area_mm2` is 0.0

#### Scenario: CAD intent
- **WHEN** the case plan has `design_intent: "cad"`
- **THEN** `overhang_area_mm2` is null

### Requirement: Baseline ratio
For a case whose `case.json` has `baseline_kpi`, the scorecard SHALL report `cost_ratio`
(case cost / `baseline_kpi.cost_usd`) and `wall_ratio` (`wall_s_total` /
`baseline_kpi.active_wall_s`), each null when either operand is absent.

#### Scenario: Ratio
- **WHEN** a case costs 3.0 USD and its baseline is 12.0 USD
- **THEN** `cost_ratio` is 0.25
