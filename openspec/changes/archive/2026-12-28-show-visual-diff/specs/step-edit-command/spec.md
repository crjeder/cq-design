# Spec Delta

## ADDED Requirements

### Requirement: Edit diff is shown to the user
The command SHALL run the diff with `--glb build/edit_diff/diff.glb` as well as `--png`, and its final report SHALL show the user the picture of the last revision (inline when the session can display files, otherwise as a path to open), the path of the 3D file, and one line saying what was removed and added. When no picture was written, the report SHALL say so.

#### Scenario: Edit delivered
- **WHEN** the edit passes the diff checks and is delivered
- **THEN** the report shows `build/edit_diff/diff.png`, names `build/edit_diff/diff.glb` and gives the removed and added volume in one line

#### Scenario: Edit rejected
- **WHEN** the retry budget is exhausted and the input is delivered unchanged
- **THEN** the report shows the last diff picture and states that it is the rejected edit, not the delivered file

#### Scenario: Comparison not possible
- **WHEN** the comparison fails because a mesh is not watertight
- **THEN** the report shows the uncoloured picture of both versions and states that the change could not be measured
