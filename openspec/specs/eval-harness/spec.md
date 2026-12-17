# eval-harness Specification

## Purpose

Provide a repeatable benchmark for the pipeline: a canonical request corpus with golden meshes and
a runner that scores first-shot success, attempts-to-pass, Chamfer distance, and cost per accepted
part -- so prompt, reference, and model-routing changes are verified empirically instead of shipped
on vibes.
## Requirements
### Requirement: Canonical eval corpus
The repository SHALL contain an `evals/cases/` corpus of approximately 10-15
canonical requests. Each case directory SHALL contain the verbatim user
request (`request.md`), a golden `BUILD_PLAN.json` that passes
`plan.py validate`, one or more golden meshes under `golden/` in the authored
frame, and a `case.json` with at minimum `tolerance_mm` and the expected part
count.

The corpus SHALL include at least one case whose golden `BUILD_PLAN.json`
declares a `joints` entry (a matched-pair block such as `pin_hinge`) linking
two parts, a `kinematics` entry sweeping that joint's declared range, and a
shared-pivot interface referenced by both parts -- exercising multi-part
mate-chain-derived placement, not independently authored literals.

The corpus SHALL include at least one round-2 correction case: a case
directory containing a `seed/` subdirectory holding a prior round's accepted
`BUILD_PLAN.json` and part script(s), whose `request.md` is phrased as a
correction to that seeded state (not a from-scratch specification), and whose
golden reflects the corrected result.

The corpus SHALL include at least one case whose `request.md` names the same
feature using both a viewing-station phrase (e.g. "visible in the South
view") and a face-normal phrase (e.g. "on the East-facing wall"), such that
conflating the two would place the feature on the opposite side under the
`prompts/planning.md` fixed compass convention (North=+Y, East=+X).

#### Scenario: Case plans are valid
- **WHEN** `plan.py validate` is run against any case's `BUILD_PLAN.json`
- **THEN** validation passes with no errors

#### Scenario: Case is self-contained
- **WHEN** a case directory is inspected
- **THEN** it contains `request.md`, `BUILD_PLAN.json`, at least one golden
  mesh, and `case.json`

#### Scenario: Joints-and-kinematics case is present
- **WHEN** the corpus is inspected
- **THEN** at least one case's `BUILD_PLAN.json` has a non-empty `joints`
  array, a non-empty `kinematics` array, and two parts that reference a
  common interface fused by that joint

#### Scenario: Round-2 correction case is present
- **WHEN** the corpus is inspected
- **THEN** at least one case directory contains `seed/` with a prior-round
  `BUILD_PLAN.json` and part script, and that case's `request.md` reads as a
  correction to the seeded state

#### Scenario: Compass-wording case is present
- **WHEN** the corpus is inspected
- **THEN** at least one case's `request.md` refers to one feature by both a
  viewing-station phrase and a face-normal phrase for opposite compass
  directions, and its golden mesh places the feature per the fixed convention

The corpus MAY additionally contain cases imported from an external
text-to-CadQuery corpus via `evals/import_external_corpus.py` (see the
`external-corpus-import` capability). An imported case's `BUILD_PLAN.json` MAY be
a synthesized single-part plan (one `parts` entry, no `units`/`joints`/
`kinematics`) rather than hand-authored, but SHALL still pass `plan.py validate`
like any other case's plan. An imported case's `request.md` is the source
corpus's original pair description, not necessarily written in this skill's usual
conversational-request style. Imported cases are distinguished from hand-authored
ones by an `"external"` entry in `case.json`'s `tags` array, not by directory
location -- both live as flat siblings under `evals/cases/`.

#### Scenario: An imported case's plan is a synthesized single-part plan
- **WHEN** a case's `case.json` `tags` array includes `"external"`
- **THEN** its `BUILD_PLAN.json` contains exactly one `parts` entry and no
  `units`, `joints`, or `kinematics` fields, and still passes `plan.py validate`

### Requirement: Case subsetting by tag
The eval runner (`evals/run_evals.py`) SHALL support a `--tags` argument
(comma-separated). When given, a case SHALL be included only if its `case.json`
`tags` array intersects the given set; a case with no `tags` key SHALL be treated
as having an empty tag set. When `--tags` is omitted, case selection SHALL be
unaffected (all cases, or the `--cases` subset if given). When both `--cases` and
`--tags` are given, the effective case set SHALL be their intersection.

#### Scenario: Tag filter selects the external corpus only
- **WHEN** the runner is invoked with `--tags external`
- **THEN** only cases whose `case.json` `tags` array contains `"external"` are
  scored

#### Scenario: Tag filter selects the canonical corpus by exclusion
- **WHEN** the runner is invoked with `--tags canonical` and every hand-authored
  case's `case.json` includes a `"canonical"` tag
- **THEN** only hand-authored cases are scored

#### Scenario: No tag filter leaves existing behavior unchanged
- **WHEN** the runner is invoked without `--tags`
- **THEN** case selection behaves exactly as it did before this field existed

#### Scenario: Cases predating the tags field are excluded by any tag filter
- **WHEN** a case's `case.json` has no `tags` key and `--tags` is given
- **THEN** that case is excluded from the run (empty tag set does not intersect
  any non-empty filter)

### Requirement: Score-only eval runs
The eval runner (`evals/run_evals.py`) SHALL, by default, score an existing
run directory without invoking any model: it reads that run's
`build/attempts.jsonl` and produced STLs and emits a scorecard. Generation
SHALL only occur behind an explicit `--generate` flag, and case subsetting
SHALL be supported via `--cases`.

#### Scenario: Default invocation spends no tokens
- **WHEN** the runner is invoked on a completed run directory without
  `--generate`
- **THEN** a scorecard is produced and no model invocation occurs

#### Scenario: Subset generation
- **WHEN** the runner is invoked with `--generate --cases enclosure,bracket`
- **THEN** only those two cases are generated and scored

### Requirement: Eval metrics
The scorecard SHALL report, per case and aggregated: first-shot success rate
(fraction of parts whose first attempt passed), mean attempts-to-pass,
symmetric Chamfer distance in mm between each produced mesh and its golden
mesh (both meshes centered by bounding-box center; no rotation solving), and
cost per accepted part. The scorecard SHALL be emitted as JSON
and as human-readable markdown.

Before computing attempt- and cost-based metrics, the runner SHALL fold
`attempts.jsonl` with `log.py`'s `fold_attempts` (group by `(part_id,
attempt)`, keep the last record in file order), so a part-script attempt
represented by more than one line — a base record plus a later
visual-review follow-up — is scored once, using its authoritative
(last-written) `outcome`.

Cost per case SHALL be a billed token cost when one was recorded, and an
estimate otherwise. The runner SHALL prefer, in order: `<case>/cost.json` (the
`claude -p` result envelope captured at generation), then
`<case>/build/cost.json` (the session-cost record's `combined` total), then an
estimate computed from telemetry `prompt_chars` and the `src/model_prices.json`
price table (input rate only, tokens ~ `prompt_chars / 4`). The scorecard SHALL
record which source each case's cost came from. The `src/model_prices.json`
table SHALL provide an input and an output rate per model.

Correspondence between a produced mesh and a golden mesh SHALL be established
geometrically, not by part identifier. The runner SHALL enumerate a case's
produced solids from the export naming contract -- the STL files in the run's
`stl/` directory, excluding fused plate files (`plate_*.stl`) and keep-out zone
files (`keep_out__*.stl`) -- and SHALL solve a one-to-one assignment between
those solids and the case's golden meshes. The assignment cost SHALL be a shape
descriptor independent of Chamfer distance, so that the reported Chamfer is not
biased by having been minimized during pairing. Chamfer SHALL be computed only
for assigned pairs. The scorecard SHALL record which produced solid was
assigned to each golden part.

The scorecard SHALL report produced-versus-golden cardinality. A golden part
left unmatched SHALL be reported as a miss and SHALL cause the case's
`within_tolerance` to be false, rather than being excluded from the average. A
case whose run directory contains no produced solids SHALL be reported in a
state distinct from a case whose metrics are merely unavailable. Surplus
produced solids beyond the golden count SHALL be reported against the case's
expected part count.

The aggregate SHALL report how many cases contributed to the mean Chamfer
distance, so that a change in the contributing case set is visible rather than
appearing as a change in the metric.

#### Scenario: Chamfer distance against golden mesh
- **WHEN** a case's produced STL matches its golden mesh exactly
- **THEN** the reported Chamfer distance is at or near 0 mm and within the
  case's `tolerance_mm`

#### Scenario: Part identifiers need not agree
- **WHEN** a case's golden part is `sliding_lid` and the run produced
  `stl/lid.stl` with matching geometry
- **THEN** the two are assigned to each other and the reported Chamfer distance
  is at or near 0 mm, with the scorecard recording `lid` as the assigned solid

#### Scenario: Multi-union part is scored per union
- **WHEN** a run's `stl/` directory contains one STL per declared union rather
  than a single STL named after the part
- **THEN** those union STLs are enumerated as produced solids and assigned to
  golden meshes like any other

#### Scenario: Plate and keep-out files are not scored
- **WHEN** a run's `stl/` directory contains `plate_1.stl` and
  `keep_out__body__cavity.stl` alongside the per-union STLs
- **THEN** neither file is treated as a produced solid, and the per-union STLs
  alone are assigned to golden meshes

#### Scenario: Assignment is not chosen by minimizing the reported metric
- **WHEN** two produced solids could each be paired with either of two golden
  meshes
- **THEN** the pairing is selected using the Chamfer-independent shape
  descriptor, and Chamfer is computed only for the resulting pairs

#### Scenario: Unmatched golden part fails the case
- **WHEN** a case has two golden parts, the run produced one solid, and that
  solid matches its assigned golden mesh within tolerance
- **THEN** the unmatched golden part is reported as a miss and the case's
  `within_tolerance` is false

#### Scenario: Empty run directory is distinguishable from a scoring gap
- **WHEN** a case's run directory contains no produced solids
- **THEN** the case is reported in a no-artifacts state distinct from
  unavailable metrics, with `within_tolerance` false

#### Scenario: Aggregate exposes its coverage
- **WHEN** the mean Chamfer distance is aggregated over cases
- **THEN** the scorecard reports the number of cases that contributed to that
  mean

#### Scenario: Cost aggregates over all attempts
- **WHEN** a part passed on attempt 3 with telemetry recording three prompt
  sizes and no billed cost was recorded
- **THEN** its cost contribution sums the estimated token cost of all three
  attempts, not only the passing one

#### Scenario: Missing telemetry degrades, not crashes
- **WHEN** a run directory lacks `build/attempts.jsonl`
- **THEN** the runner still reports Chamfer metrics and marks attempt- and
  cost-based metrics as unavailable

#### Scenario: Recorded billed cost is preferred over the estimate
- **WHEN** a case run directory contains `cost.json` with a `total_cost_usd`
- **THEN** the scorecard uses that value for the case's cost and marks the
  case's cost source as recorded, not the `prompt_chars` estimate

#### Scenario: Estimate is used when nothing was recorded
- **WHEN** a case run directory has telemetry but neither `cost.json` nor
  `build/cost.json`
- **THEN** the scorecard falls back to the `prompt_chars` estimate and marks the
  case's cost source as an estimate

#### Scenario: A base-plus-follow-up attempt is counted once
- **WHEN** `attempts.jsonl` holds a base record for `part_id: "lid"`,
  `attempt: 1`, `outcome: "pass"` and a later follow-up record for the same
  `part_id`/`attempt` with `outcome: "fail"` (a visual-review mismatch)
- **THEN** `attempts_to_pass` and `first_shot_rate` treat this as one attempt
  with `outcome: "fail"` (the folded, last-written record), not as two
  attempts

### Requirement: Generation captures the result envelope
When `run_evals.py` generates a case (`--generate`), it SHALL invoke `claude -p`
with `--output-format json`, capture the result envelope, and write the case's
`session_id`, `num_turns`, `duration_ms`, `total_cost_usd`, and token `usage`
block to `<case>/cost.json`. A generation that times out or whose output cannot
be parsed SHALL leave `<case>/cost.json` unwritten rather than write a partial or
guessed record.

Before invoking `claude -p`, generation SHALL check the case directory for a
`seed/` subdirectory. When present, its contents SHALL be copied into the
case's working directory first, and the request prompt SHALL be framed as a
correction to that seeded state rather than a from-scratch request. When
`seed/` is absent, generation SHALL behave exactly as before: an empty working
directory and a from-scratch request.

#### Scenario: Envelope written on a successful generation
- **WHEN** a case is generated and `claude -p` returns a JSON result envelope
- **THEN** `<case>/cost.json` exists and contains `total_cost_usd` and the
  `usage` token counts from that envelope

#### Scenario: Timed-out generation writes no cost file
- **WHEN** a case generation times out
- **THEN** `<case>/cost.json` is not created, and scoring falls back to
  `build/cost.json` or the estimate

#### Scenario: Seeded case starts from a prior accepted state
- **WHEN** a case directory contains `seed/` with a `BUILD_PLAN.json` and part
  script, and generation runs with `--generate`
- **THEN** those files exist in the case's working directory before
  `claude -p` is invoked, and the prompt frames `request.md` as a correction

#### Scenario: Unseeded case is unaffected
- **WHEN** a case directory has no `seed/` subdirectory
- **THEN** generation starts in an empty working directory exactly as before
  this change

### Requirement: Eval discipline in the skill
SKILL.md SHALL instruct that the eval suite be run (score mode over a fresh or
prior generation) before and after any change to prompts, references, or model
routing, and that the part loop (`skill/phase3_build.md`) append one telemetry
record per attempt via the telemetry helper.

#### Scenario: Part loop includes the telemetry step
- **WHEN** the skill's part loop (`skill/phase3_build.md`) is followed for one attempt
- **THEN** it directs appending one record to `build/attempts.jsonl` via
  `log.py attempt` as a mandatory loop step once the attempt's outcome (including
  any visual review) is decided

### Requirement: CADGenBench runner rejects a run directory under .claude

`evals/cadgenbench_run.py` SHALL exit non-zero before generating any fixture when
`--run-dir` resolves to a path containing a `.claude` component, and SHALL print the reason.

#### Scenario: Run dir under .claude
- **WHEN** `--run-dir` is `D:/x/.claude/worktrees/w/run1`
- **THEN** the runner exits non-zero without creating `_work/`

#### Scenario: Run dir elsewhere
- **WHEN** `--run-dir` has no `.claude` component
- **THEN** the runner proceeds as before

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

### Requirement: Under-specified and control eval cases
The corpus SHALL include four under-specified cases, each whose `request.md` omits exactly one
named category, and two well-specified control cases. A case MAY carry an `expect` block in
`case.json`: `{"ask": true|false, "category": "<name>"}`. When `ask` is true, `category` SHALL be
one of `missing_dimension`, `conflicting_constraint`, `unstated_frame`, `unstated_fit_load`, and
the four under-specified cases SHALL cover all four categories once each. When `ask` is false,
`category` SHALL be absent or `null`. The two controls SHALL have `expect.ask` false. These six
cases are exempt from the "approximately 10-15" corpus size. An under-specified case (`ask` true)
MAY omit `BUILD_PLAN.json` and `golden/`, since no single geometry is correct; a control SHALL
be a full self-contained case like any other.

#### Scenario: Four categories are covered
- **WHEN** the corpus is inspected
- **THEN** exactly four cases have `expect.ask` true and their `category` values are the four
  named categories, one each

#### Scenario: Controls are well specified
- **WHEN** the corpus is inspected
- **THEN** at least two cases have `expect.ask` false, each with a golden plan and mesh

#### Scenario: Malformed expect block is rejected
- **WHEN** a case's `expect` has a non-boolean `ask`, or `ask` true with an unknown or missing
  `category`
- **THEN** the corpus validation test fails for that case

### Requirement: Ask-rate scoring
`evals/run_evals.py` SHALL score, for each case with an `expect` block, whether the run asked,
defined as the run's `BUILD_PLAN.json` `request_log` containing at least one entry of kind
`clarification`. A missing plan or absent `request_log` SHALL count as not asked. Per case it SHALL
report `asked_when_needed` (1.0 or 0.0, for `expect.ask` true) and `asked_when_not` (1.0 or 0.0, for
`expect.ask` false), each null for the other kind of case and for cases without `expect`. The
aggregate SHALL report `asked_when_needed` and `asked_when_not` as two separate means over the
non-null values, null when none exist. `scorecard.json` and `scorecard.md` SHALL print both rates.
Cases with `expect.ask` true and no `BUILD_PLAN.json` SHALL NOT be chamfer-scored.

#### Scenario: Needed question asked
- **WHEN** a case with `expect.ask` true is scored against a run whose `request_log` has a
  `clarification` entry
- **THEN** that case's `asked_when_needed` is 1.0 and `asked_when_not` is null

#### Scenario: Control triggers a question
- **WHEN** a case with `expect.ask` false is scored against a run whose `request_log` has a
  `clarification` entry
- **THEN** that case's `asked_when_not` is 1.0 and the aggregate `asked_when_not` is greater than
  it would be had the control not asked

#### Scenario: Asking everywhere cannot win
- **WHEN** a run asks on every case
- **THEN** the aggregate `asked_when_needed` is 1.0 and `asked_when_not` is 1.0, both printed

#### Scenario: No request_log counts as not asked
- **WHEN** a case with `expect.ask` true is scored against a run with no `BUILD_PLAN.json`
- **THEN** its `asked_when_needed` is 0.0

### Requirement: Unattended generation records questions
For a case that has an `expect` block, `--generate` SHALL instruct the agent to record any
question it would ask the user as a `clarification` `request_log` entry and then proceed on a stated
assumption. For a case without `expect` the generation prompt SHALL be unchanged.

#### Scenario: Expect case prompt
- **WHEN** the generation prompt is built for a case with `expect`
- **THEN** it directs the agent to log a `clarification` entry instead of forbidding questions

#### Scenario: Legacy case prompt unchanged
- **WHEN** the generation prompt is built for a case without `expect`
- **THEN** it is identical to the prompt before this change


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

### Requirement: First-attempt executability metric
The scorecard SHALL report, per case and aggregated, `first_attempt_executable_rate`: the
fraction of parts whose first-written `attempts.jsonl` record has `outcome` `pass`, i.e. the
script executed cleanly on its first try per the wrapper's `success` / `errors`. The metric
SHALL be computed from the raw (unfolded) records, so a later visual-review follow-up record
for the same attempt does not change it. The per-case value SHALL be null, shown `n/a` in the
markdown, when the case has no `attempts.jsonl`; the aggregate SHALL be the mean over cases
with a value.

#### Scenario: Clean first run
- **WHEN** a part's first record is `outcome: pass`
- **THEN** it counts as executable on the first attempt

#### Scenario: Wrapper failure on first run
- **WHEN** a part's first record is `outcome: fail` with a wrapper error type, and a later attempt passes
- **THEN** it does not count as executable on the first attempt

#### Scenario: Visual-review failure does not count against executability
- **WHEN** a part's attempt-1 base record is `pass` and a later `visual_mismatch` follow-up record is appended for attempt 1
- **THEN** it counts as executable on the first attempt, while `first_shot_rate` (folded) treats it as failed

#### Scenario: No telemetry
- **WHEN** a case has no `build/attempts.jsonl`
- **THEN** its `first_attempt_executable_rate` is null and shown as `n/a`

### Requirement: Generation records an output-token stop

`evals/run_evals.py --generate` SHALL, when a case's result envelope shows the run ended
because it ran out of output tokens, print an error naming the case and the signalling
envelope field and value, and SHALL record an `output_token_limit` entry (field and value)
in that case's `cost.json`. Both generation runners (`run_evals.py` and
`cadgenbench_run.py`) SHALL write the same `cost.json` entry. A case without the signal
SHALL have no such entry.

#### Scenario: Truncated generation is distinguishable
- **WHEN** a case's envelope carries the output-token-limit signal
- **THEN** `<case>/cost.json` has `output_token_limit` with the field and value, and stderr names the case

#### Scenario: Normal generation
- **WHEN** a case's envelope has no such signal
- **THEN** `cost.json` has no `output_token_limit` key
