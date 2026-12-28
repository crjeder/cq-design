# Dimension Validation Checkpoint

## Purpose

TBD - Defines requirements for the dimension-validation checkpoint that occurs before BUILD_PLAN.json is generated, ensuring looked-up dimensions are verified by the user before planning proceeds.

## Requirements

### Requirement: Found dimensions are presented in a structured table before plan generation
After all dimension research is complete and before generating `BUILD_PLAN.json`, the skill SHALL write `parameters.py` and present a markdown table of its real-world dimensions, taking every row from that file, with the following columns:

| Column | Content |
|--------|---------|
| Constant | The `parameters.py` name (e.g. `IPHONE_15_PRO_WIDTH_MM`) |
| Value (mm) | The value in the file, `-1` if not found |
| Origin | `user`, `researched` or `assumed` |
| Source | The comment's text: how it was measured, URL(s), or the basis of a guess; for researched values also `confirmed`, `single-source` or `conflict` |

The table SHALL be presented together with the approved-intent reformulation
(`approved-intent` spec) as the single Phase 1 exit checkpoint, taking one approval from
the user for both. The skill SHALL NOT present the reformulation and the table as two
separate approval rounds.

The skill SHALL NOT generate `BUILD_PLAN.json` until the user has acknowledged or corrected the checkpoint, and SHALL NOT accept approval while any row carries `-1`: such a row SHALL first be resolved to a sourced value, or to an `assumed` value the user accepts.

#### Scenario: All dimensions confirmed from two sources
- **WHEN** every looked-up dimension was found in two agreeing sources
- **THEN** every row is `researched` with `confirmed` in its source and the skill asks the user to approve the table together with the reformulation

#### Scenario: One dimension has only a single source
- **WHEN** a dimension was found in only one source
- **THEN** that row's source says `single-source` and the skill asks the user to confirm before proceeding

#### Scenario: Sources conflict
- **WHEN** two sources give different values for the same dimension
- **THEN** that row shows `-1` with both values and `conflict` in its source, and the skill asks the user to provide the correct value

#### Scenario: Dimension not found
- **WHEN** a required dimension could not be found in any source
- **THEN** that row shows `-1` and the skill asks the user for the correct value before continuing

#### Scenario: A parameter-level unknown is assumed rather than asked
- **WHEN** a dimension that does not belong to an existing object has no source and guessing it wrong would cost only a parameter edit
- **THEN** the skill fills the row with a concrete value at origin `assumed`, and the reformulation presented alongside names it as an assumption

#### Scenario: Approval is refused while a row is missing
- **WHEN** the user approves the checkpoint while one row still shows `-1`
- **THEN** the skill does not proceed to Phase 2 and asks for that value or for permission to assume one

#### Scenario: Reformulation and table are approved in one round
- **WHEN** the Phase 1 exit checkpoint is presented
- **THEN** the reformulated request and the dimension table appear in the same message and one user approval covers both

---

### Requirement: User corrections are applied to the generated plan
If the user provides a corrected value for any dimension during the checkpoint review, the skill SHALL edit that constant in `parameters.py` and use it when generating `BUILD_PLAN.json`, not the looked-up value. If the user corrects the reformulation, the corrected reading SHALL be the text written to `intent`.

`parameters.py` SHALL exist in the caller's working directory when the checkpoint is
shown, and SHALL hold the corrected values before Phase 2 starts. From then on it is the
only source of dimensions: no other table or research file is read for a value. Phase 2
updates the same file only when planning introduces or changes a dimension.

#### Scenario: User corrects a value inline
- **WHEN** the user says "the depth should be 8.5, not 8.0"
- **THEN** the constant becomes 8.5, tagged `user`, and the plan uses it

#### Scenario: User corrects the reformulation inline
- **WHEN** the user says "the lid snaps on, it doesn't screw on"
- **THEN** the corrected reading is what is written to `intent`, and the correction is appended to `request_log`

#### Scenario: User approves without changes
- **WHEN** the user confirms the table is correct
- **THEN** the plan uses the values in `parameters.py` unchanged

#### Scenario: An assumed value is recorded with its status
- **WHEN** the approved table carries a row at origin `assumed`
- **THEN** `parameters.py` records that value with `assumed` and its basis in its comment

#### Scenario: Provenance written at approval

- **WHEN** the user approves the dimension table
- **THEN** `parameters.py` holds the approved values, and a journal milestone is
  appended, before the planning prompt is rendered

#### Scenario: Session interrupted after approval

- **WHEN** the session is cut off after the table is approved but before
  `BUILD_PLAN.json` exists
- **THEN** `parameters.py` holds every approved dimension and its source, so the
  resumed session re-runs no web lookups

### Requirement: The exit checkpoint includes the concept sketch

The Phase 1 exit checkpoint SHALL present the concept sketch (see `concept-sketch`) together with the dimension table. Approval SHALL cover both, and the `dimensions_approved` milestone SHALL be recorded only after both are approved.

#### Scenario: Both approved
- **WHEN** the user approves the dimensions and the sketch
- **THEN** `dimensions_approved` is journaled

#### Scenario: Sketch rejected
- **WHEN** the user rejects the sketch
- **THEN** no `dimensions_approved` milestone is written until a revised sketch is approved

### Requirement: Phase 1 states a tolerance margin by dimension source
`skill/phase1_requirements.md` SHALL give a tolerance margin for a dimension according to its source: 0.5 mm for hand-measured, 0.2 mm for a datasheet value, 2 mm for a guess, and SHALL relate each to the `parameters.py` origin tags (`# user`, `# researched`, `# assumed`).

#### Scenario: Table present with three sources
- **WHEN** `skill/phase1_requirements.md` is read
- **THEN** it lists hand-measured, datasheet and guess with their margins

#### Scenario: Guess is named as an assumption
- **WHEN** a dimension is a guess
- **THEN** the guidance directs that it be named as an assumption in the reformulation, consistent with the existing assume rule

### Requirement: A real object's dimension is not guessed without the user
For a dimension of an existing physical object that the part must fit, and that no source gives, the skill SHALL ask the user to measure it. It SHALL record a guess only after the user approves that value, tagged `assumed` with its basis.

#### Scenario: Unsourced mating dimension
- **WHEN** the part must fit an object whose width no source gives
- **THEN** the skill asks the user to measure it and does not fill in a number of its own

#### Scenario: User cannot measure now
- **WHEN** the skill proposes a value and the user approves it
- **THEN** `parameters.py` records it as `# assumed: <basis>`
