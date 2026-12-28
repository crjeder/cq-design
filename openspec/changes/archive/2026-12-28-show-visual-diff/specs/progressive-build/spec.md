# Spec Delta

## ADDED Requirements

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
