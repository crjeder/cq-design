# part-geometry-diff Specification

## Purpose

Keep the geometry of every part as the user last saw it and show the user, in 3D, what each later stage or improvement round changed against it.

## Requirements

### Requirement: A part is compared with the version last shown
`src/part_diff.py build/<name>.py` SHALL compare the script's current build-pose geometry with the stored baseline `build/diff_baseline/<name>.stl`, and then replace that baseline with the current geometry. It SHALL print one JSON object with `success`, `errors`, `mark` and `diff`, where `diff` is the `diff_models.py` result object, or null when there was nothing to compare. A changed part SHALL get `preview/<name>_diff.png` and `preview/<name>_diff.glb`.

#### Scenario: First version
- **WHEN** the command runs for a script that has no baseline
- **THEN** the baseline is written, `diff` is null, and no picture or 3D file is written

#### Scenario: Geometry changed
- **WHEN** a part gains a 10 mm cube after its baseline was stored
- **THEN** `diff.only_b_volume` is about 1000, `diff.png` and `diff.glb` name existing files, and the baseline holds the new geometry

#### Scenario: Multi-union part
- **WHEN** the script's `result` is a dict of unions
- **THEN** all unions are compared together and declared keep-out zones are left out

### Requirement: Accepting a part records the mark in the same command
With `--accept`, `part_diff.py` SHALL also record the script as `accepted` in script history, before the comparison, and return the result under `mark`. Without `--accept` it SHALL record no mark and `mark` SHALL be null.

#### Scenario: Acceptance
- **WHEN** `part_diff.py build/lid.py --accept` runs
- **THEN** `script_history.py restore accepted build/lid.py` later restores exactly this source

#### Scenario: Stage checkpoint
- **WHEN** `part_diff.py build/lid.py` runs without `--accept`
- **THEN** script history gains no `mark` event

### Requirement: The baseline is geometry, not source
The baseline SHALL be the mesh of the part as it was compared. It SHALL NOT be produced by re-running an earlier version of the script, because a step script takes its dimensions from the current `BUILD_PLAN.json`.

#### Scenario: Only a plan dimension changed
- **WHEN** a plan parameter of a step-script part changes, the script stays byte-identical, and the command runs again
- **THEN** the diff shows the dimension change

### Requirement: Unchanged geometry shows nothing
When the comparison reports `identical: true`, `part_diff.py` SHALL NOT write a picture or 3D file, and `diff.png` and `diff.glb` SHALL be null.

#### Scenario: Refactored script
- **WHEN** a script is rewritten without changing the geometry and the command runs
- **THEN** `diff.identical` is true, `diff.png` and `diff.glb` are null and no file is written

#### Scenario: Accepted right after its last checkpoint
- **WHEN** the finished part is accepted with the geometry the user saw at the last stage checkpoint
- **THEN** the mark is recorded and no diff is shown

### Requirement: A failed diff never blocks the build
`success` SHALL be false, with exit code 1, only when the script does not exist or the `accepted` mark cannot be recorded. A failure to build the mesh, compare or draw SHALL be reported in `errors` with `type`, `message` and `hint` and SHALL leave the exit code 0. The baseline SHALL be replaced whenever the current mesh could be produced, and left as it was otherwise.

#### Scenario: Comparison fails
- **WHEN** the volume comparison fails for a changed part
- **THEN** `success` is true, `errors` names the failure, the picture shows both versions uncoloured, `diff.glb` is null, and the baseline holds the new geometry

#### Scenario: Script accepted as-is does not run
- **WHEN** a part whose script raises an error is accepted as-is
- **THEN** the script is marked, `success` is true, `errors` has a `script_error` entry and the old baseline is unchanged

#### Scenario: No script
- **WHEN** the script path does not exist
- **THEN** `success` is false and the exit code is 1

### Requirement: Accepted changes are shown to the user
Whenever accepting a part returns a `diff.png`, the orchestrator SHALL show the user that picture and the path of the 3D file, with a one-line summary: what changed, the removed and added volume, and any change of the outer size. It SHALL do so for first acceptance after audit retries, design-approval changes, dimension edits, kept gate-fix rounds and post-delivery corrections, without waiting for an answer and without reading the picture into its own context.

#### Scenario: Post-delivery correction
- **WHEN** the user asks for a wider slot after delivery and the corrected part is accepted
- **THEN** the user sees the slot walls in red and one line with the removed volume before the delivery report is repeated

#### Scenario: Audit retry
- **WHEN** the auditor fails a part, the builder fixes it, and the part is then accepted
- **THEN** the user sees one diff between the last version shown and the accepted part

#### Scenario: Reverted gate round
- **WHEN** a gate-fix round is reverted to `accepted`
- **THEN** no diff is shown for that round and the baseline is unchanged

#### Scenario: Client cannot display files
- **WHEN** the session has no way to display an image inline
- **THEN** the message gives the path of the picture so the user can open it

### Requirement: Round diffs are not repeated as delivery previews
The Phase 4 delivery report SHALL NOT list `preview/*_diff.png` or `preview/*_diff.glb` among the part previews. Those files describe one stage or round and were shown at that time.

#### Scenario: Delivery after a gate-fix round
- **WHEN** a part's diff files exist from an earlier round and the project is delivered
- **THEN** the report shows the part's previews without the diff files
