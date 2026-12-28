# Progressive Build

## Purpose

Defines requirements for a progressive (staged, user-checkpointed) build mode in the Phase 3 part loop, where complex parts are constructed stage by stage with user checkpoints between each, gated by a stated complexity heuristic and overridable by the user, while converging on the same completion bar as the autonomous build.

## Requirements

### Requirement: The plan's review policy selects progressive or autonomous build per part

The Phase 3 part loop SHALL decide per part whether to build progressively (staged,
with user checkpoints) or autonomously (the existing single-shot loop), driven by
the plan's effective `review_policy` (see `planning-phase` spec):

- `every_stage` (default): every part builds progressively.
- `checkpoints`: a part builds progressively when it has at least one `interfaces`
  entry OR its `blocks_needed` count meets or exceeds a stated threshold (the
  complexity gate); otherwise it builds autonomously. The gate condition and
  threshold SHALL be stated as tunable values in the Phase 3 build documentation
  (`skill/phase3_build.md`).
- `minimal`: every part builds autonomously; no stage checkpoints are shown.

#### Scenario: every_stage builds every part progressively

- **WHEN** the plan's effective `review_policy` is `every_stage`
- **THEN** every part is built progressively with user checkpoints between stages,
  regardless of its interfaces or blocks_needed count

#### Scenario: checkpoints applies the complexity gate

- **WHEN** the plan's effective `review_policy` is `checkpoints` and a part has at
  least one `interfaces` entry or a `blocks_needed` count at or above the threshold
- **THEN** the part is built progressively with user checkpoints between stages

#### Scenario: checkpoints skips simple parts

- **WHEN** the plan's effective `review_policy` is `checkpoints` and a part has no
  `interfaces` and a `blocks_needed` count below the threshold
- **THEN** the part is built with the existing autonomous part loop and no
  progressive checkpoints are shown

#### Scenario: minimal builds every part autonomously

- **WHEN** the plan's effective `review_policy` is `minimal`
- **THEN** every part is built with the existing autonomous part loop and no
  progressive checkpoints are shown

#### Scenario: Gate values are stated in the Phase 3 build documentation

- **WHEN** a reader consults `skill/phase3_build.md`
- **THEN** the complexity gate condition and threshold used under `checkpoints` are
  stated explicitly as tunable values

### Requirement: Progressive build proceeds in stages with a checkpoint between each

Progressive build SHALL construct a part in the ordered stages base shape, then features, then finishing. At each stage the loop SHALL write the current `build/<part_id>.py`, validate and render it, run the visual self-review scoped to the features expected at that stage, and then pause at a checkpoint before proceeding. The user SHALL always review a geometrically valid stage: geometry errors at a stage SHALL be fixed before its checkpoint is shown.

#### Scenario: Stage order
- **WHEN** a part is built progressively
- **THEN** stages are produced in the order base shape, features, finishing

#### Scenario: Stage is validated before its checkpoint
- **WHEN** a stage is authored
- **THEN** it is run through `run_cadquery_model.py --preview` and any geometry errors are fixed before the checkpoint is presented to the user

#### Scenario: Visual self-review runs per stage
- **WHEN** a stage passes geometry validation
- **THEN** the visual self-review checklist is applied to that stage scoped to the features expected so far, before the checkpoint

### Requirement: Each checkpoint presents the stage and offers approve, request-change, or skip-remaining

At each checkpoint Claude SHALL display the staged preview PNG and a one-line summary of what the stage added, then wait for the user. The user SHALL be able to approve (advance to the next stage), request a change (re-author the current stage with the feedback, then re-present the checkpoint), or skip remaining checkpoints (finish the part with the autonomous loop).

#### Scenario: Approve advances
- **WHEN** the user approves a checkpoint
- **THEN** the loop advances to the next stage, or completes the part if finishing was the last stage

#### Scenario: Request change re-authors the stage
- **WHEN** the user requests a change at a checkpoint
- **THEN** the current stage is re-authored applying the feedback, re-validated and re-reviewed, and the checkpoint is presented again

#### Scenario: Skip remaining finishes autonomously
- **WHEN** the user chooses to skip remaining checkpoints
- **THEN** the rest of the part is completed with the autonomous loop and no further checkpoints are shown for that part

### Requirement: Build mode is user-overridable regardless of the review policy

The user SHALL be able to force progressive build or force autonomous build for a
part or a run, overriding the effective `review_policy`-driven selection. Absent an
override, the `review_policy` selection SHALL apply.

#### Scenario: User forces autonomous on a part that review_policy would stage

- **WHEN** the user opts out of progressive build for a part that the effective
  `review_policy` would otherwise build progressively
- **THEN** the part is built autonomously with no checkpoints

#### Scenario: User forces progressive on a part that review_policy would not stage

- **WHEN** the user opts in to progressive build for a part that the effective
  `review_policy` would otherwise build autonomously
- **THEN** the part is built progressively with checkpoints

#### Scenario: No override uses the review policy

- **WHEN** the user gives no mode override
- **THEN** the plan's effective `review_policy` decides the mode, per the previous
  requirement

### Requirement: Progressive and autonomous paths converge on the same completion bar

Regardless of build mode, a completed part SHALL satisfy the same plan dimensions and pass the full visual self-review at completion. Progressive build SHALL NOT lower the completion criteria.

#### Scenario: Progressive part meets the autonomous completion bar
- **WHEN** a part finishes via progressive build
- **THEN** its final geometry satisfies the plan dimensions within tolerance and passes the full visual self-review, the same as an autonomously built part

### Requirement: Each checkpoint shows what the stage changed
Before presenting a stage or profile-stub checkpoint, the orchestrator SHALL run `part_diff.py` on the script behind it and, when it returns a picture, show that picture and the path of the 3D file with the checkpoint. The comparison SHALL be against the version shown at the previous checkpoint of the same script. A diff that is missing or failed SHALL NOT delay the checkpoint.

#### Scenario: Features stage after the base shape
- **WHEN** the features stage cuts a cavity and adds four feet to an approved base shape
- **THEN** the checkpoint shows the cavity faces in red and the feet in green

#### Scenario: Requested change to a stage
- **WHEN** the user asks for a change at a checkpoint and the stage is presented again
- **THEN** the diff shows the new attempt against the attempt the user commented on

#### Scenario: Reworked profile stub
- **WHEN** the user asks for a change to the profile stub
- **THEN** the diff shows the new stub against the earlier stub

#### Scenario: First base shape
- **WHEN** the base shape is presented for the first time
- **THEN** no diff is shown, and the part is not compared with the profile stub

#### Scenario: Finishing adds no geometry
- **WHEN** the finishing stage leaves the geometry unchanged
- **THEN** the checkpoint says that nothing changed and shows no diff picture
