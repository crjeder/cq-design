## ADDED Requirements

### Requirement: Efficiency metrics
The scorecard SHALL report per case `mean_wall_s_per_attempt` (the sum of `wall_ms` over
the raw, unfolded `attempts.jsonl` records divided by the number of folded attempts, in
seconds), `tool_ms` (an object of summed `ms` per `tool` from
`<case>/build/tool_calls.jsonl`), and `render_count` (lines with
`tool: "render_preview"`). A metric SHALL be null when its source data is absent: no
record carries `wall_ms`, or the tool-call log does not exist. The markdown scorecard
SHALL show wall seconds per attempt and render count per case, rendering null as `n/a`.
A case whose logs predate these fields SHALL still score every other metric unchanged.

#### Scenario: Metrics with timing data
- **WHEN** a case has two folded attempts whose raw records sum to `wall_ms: 12000`, and
  a tool-call log with three `render_preview` lines of 500 ms each
- **THEN** its scorecard row has `mean_wall_s_per_attempt: 6.0`, `render_count: 3`, and
  `tool_ms.render_preview: 1500`

#### Scenario: Pre-change log still scores
- **WHEN** a case's `attempts.jsonl` has no `wall_ms` and there is no `tool_calls.jsonl`
- **THEN** `mean_wall_s_per_attempt`, `tool_ms` and `render_count` are null, the markdown
  row shows `n/a` for wall time and renders, and first-shot rate and attempts-to-pass are
  as before
