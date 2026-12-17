# model-checks Specification

## Purpose
Lets a part script declare measurable constraints next to its geometry, re-measured on every build, so a broken dependency between shapes surfaces as a warning instead of passing silently.

## Requirements

### Requirement: Part scripts may declare CHECKS
A part script MAY define a module-level `CHECKS` list. Each entry SHALL be a dict with a `kind` of `clearance`, `overlap` or `volume`, a `name`, and the shapes it refers to by the script's variable names. `clearance` takes `a`, `b`, `min` and optional `max` (mm, minimum distance between the two shapes). `overlap` takes `a`, `b` and `max` (mm3 of intersection volume, default 0). `volume` takes `part` and `min` and/or `max` (mm3). A script without `CHECKS` SHALL behave exactly as before.

#### Scenario: Clearance within bounds
- **WHEN** `CHECKS` holds a clearance of min 0.15 and max 0.25 between `lid` and `tub` and the measured gap is 0.2 mm
- **THEN** no `check_failed` entry is emitted

#### Scenario: Clearance out of bounds
- **WHEN** the same check measures a 0.05 mm gap
- **THEN** `errors` contains exactly one entry with `type: "check_failed"` whose message names the check and gives measured value and bounds, and `success` is true

#### Scenario: Unknown shape or kind
- **WHEN** an entry names a variable the script does not define, or an unknown `kind`
- **THEN** `errors` contains a `check_failed` entry for that check saying so, and the build is not failed

### Requirement: Failing checks are fixed in the model
The builder prompt SHALL state that a failing check is fixed by changing the model, and that check bounds are never loosened, removed or renamed to clear a warning.

#### Scenario: Builder prompt carries the rule
- **WHEN** `prompts/builder.md` is read
- **THEN** it contains the no-loosening rule
