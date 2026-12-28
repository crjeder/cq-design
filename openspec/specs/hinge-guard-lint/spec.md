## Purpose

Quality-gate stage that makes a pre-existing, hand-rolled revolute-hinge script's
missing seating guard visible at gate time, not only a newly-authored one. Closes the
gap where a merged construction-time assertion (`cq_verify.verify_seated`) only helps a
part that is re-authored under the rule.

## Requirements

### Requirement: Hinge-associated script missing its seating guard is flagged
The quality gate SHALL treat a hinge-associated union whose part script builds
boolean unions without any `verify_seated`, `verify_backed`, or `pin_hinge` call as a
blocking error, not an advisory warning. A union is hinge-associated when it is the
`moving_union` of a `kinematics` entry with `type: "revolute"`, or a member of a
`joints` entry whose `block` is `pin_hinge`.

#### Scenario: Hand-rolled hinge script with no guard call is flagged
- **WHEN** a plan's `kinematics` has a revolute entry with `moving_union: "cradle"`
  and `build/cradle.py` builds the union from raw CadQuery calls with no guard call
- **THEN** the gate report's `issues` include one blocking `hinge_guard_missing`
  error naming the `cradle` union, and the gate does not pass

#### Scenario: Script using verify_seated is silent
- **WHEN** the same plan's `build/cradle.py` calls
  `cq_verify.verify_seated(riser, knuckle, "-z", "hinge_ear")`
- **THEN** no `hinge_guard_missing` finding is emitted for that union

#### Scenario: Script built via the pin_hinge block is silent
- **WHEN** a part's script constructs its union via
  `blocks.joints.pin_hinge(...)`
- **THEN** no `hinge_guard_missing` finding is emitted for that union

#### Scenario: Non-hinge part is never checked
- **WHEN** a part's unions are not the `moving_union` of any revolute
  `kinematics` entry and not a member of any `pin_hinge` joint
- **THEN** the stage emits no finding for that script, regardless of what
  boolean calls it contains

#### Scenario: Multi-union script checks only its hinge-associated union
- **WHEN** a part declares two unions in its `unions` array, one of which is
  a revolute `kinematics` entry's `moving_union` and the other is not, and
  the script contains no guard call for either
- **THEN** the blocking finding names only the hinge-associated union, not the
  unrelated one

#### Scenario: Ball-joint (spherical) kinematics is not covered by this check
- **WHEN** a `kinematics` entry has `type: "spherical"`
- **THEN** the stage does not treat that entry's `moving_union` as
  hinge-associated and emits no finding based on it
