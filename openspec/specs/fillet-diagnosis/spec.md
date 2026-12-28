# fillet-diagnosis Specification

## Purpose

Tells the part author which edges make a fillet or chamfer fail and what size would pass, so the
fix is targeted instead of guessed.

## Requirements

### Requirement: A failed fillet or chamfer reports the failing edges and a passing size
When a model run fails because a fillet or chamfer operation could not be built, the error's
`hint` SHALL state the operation, the requested size, the edges that fail alone, the pairs that
fail together, and the largest size found that passes for the whole edge set. Edges SHALL be
identified by index and midpoint.

#### Scenario: Fillet larger than the adjacent edge
- **WHEN** a box with a 2 mm edge has the adjoining edges filleted at 3 mm
- **THEN** the hint lists those edges as failing alone
- **AND** reports a passing size below 3 mm

#### Scenario: Edges that only fail in combination
- **WHEN** two edges each pass at the requested size but fail when treated together
- **THEN** the hint lists them as a failing pair

#### Scenario: Chamfer failure
- **WHEN** a chamfer fails
- **THEN** the hint carries the same findings for the chamfer length

#### Scenario: Reported size is usable
- **WHEN** a passing size is reported
- **THEN** applying it to the same edge set yields a valid solid

### Requirement: Diagnosis does not change the run's contract or outputs
Diagnosis SHALL NOT add, remove or rename JSON output keys, change the error type, the success
flag or the exit code, or write any delivered file. It SHALL NOT run on a successful run.

#### Scenario: Failed run keeps its shape
- **WHEN** a run fails on a fillet
- **THEN** the output has the same keys, error type and exit code as without diagnosis

#### Scenario: Successful run
- **WHEN** a run succeeds
- **THEN** the model script is not executed a second time for diagnosis

### Requirement: Diagnosis is bounded and degrades safely
Diagnosis SHALL be time-bounded and isolated from the wrapper. On timeout or kernel crash the hint
SHALL carry the findings gathered so far and say they are incomplete; with none, the original hint
SHALL remain.

#### Scenario: Kernel crash during the failing operation
- **WHEN** the process dies inside a fillet or chamfer call
- **THEN** the hint names that call's size and edges
- **AND** the wrapper still emits its JSON output

#### Scenario: Time budget exhausted
- **WHEN** the edge set is too large to test within the budget
- **THEN** the hint reports the findings so far and marks them incomplete
