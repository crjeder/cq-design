## ADDED Requirements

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
