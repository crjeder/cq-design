# fit-gauge Specification

## Purpose

Lets the user test one risky fit of a part with a small print before printing the whole part: when a gauge is suggested, how it is cut from the finished part, when cutting is refused, and how its result changes the design.

## Requirements

### Requirement: Gauge is a piece of the finished part

The skill SHALL provide `src/fit_gauge.py cut <part> <interface>`, which SHALL write the intersection of the part's own finished solid with a box around that plan interface. It SHALL NOT rebuild, scale or offset any surface of the part. The interface SHALL be selected by its `name`, or by its zero-based index in `interfaces[]` when it has none.

#### Scenario: Bearing seat

- **WHEN** a gauge is cut for a 22 mm bearing seat modelled at radius 11.12 mm with a radius 8 mm bore below it
- **THEN** the gauge contains cylindrical faces of radius 11.12 mm and 8 mm, and its volume is smaller than the part's

#### Scenario: Part corrected after the first gauge

- **WHEN** the clearance is changed in the plan, the part is rebuilt and re-oriented, and the gauge is cut again
- **THEN** the new gauge has the corrected radius and replaces the earlier file

#### Scenario: Unnamed interface

- **WHEN** the interface at index 1 has no `name` and `cut <part> 1` is run
- **THEN** the gauge is cut around that interface

### Requirement: Box covers the interface plus a margin

The box SHALL be a cube centred on the interface's `position_mm`, whose half edge is half the `diameter_mm`, or half the diagonal of `size_mm`, plus a margin. The margin SHALL default to 5 mm and SHALL be settable with `--margin`.

#### Scenario: Round interface with the default margin

- **WHEN** a gauge is cut for an interface with `diameter_mm` 22 in the middle of a large plate
- **THEN** the gauge measures 32 mm across in both horizontal directions

#### Scenario: Larger margin

- **WHEN** the same gauge is cut with `--margin 10`
- **THEN** it measures 42 mm across in both horizontal directions

### Requirement: Gauge keeps the part's print orientation

The gauge SHALL be written in the print pose accepted for its union in `orientations.json`, including geometry that depends on that pose, with the box aligned to the print bed and the lowest point of the gauge at Z = 0. Without an accepted orientation, or when the part script changed after the orientation was accepted, the command SHALL write nothing and report `orientation_missing` or `orientation_stale`.

#### Scenario: Part printed on its side

- **WHEN** the accepted orientation tilts the part and a gauge is cut
- **THEN** the interface axis has the same direction as in the part's own print-pose file, and the gauge rests on Z = 0

#### Scenario: Teardrop bore

- **WHEN** the part script shapes a bore by the print direction
- **THEN** the gauge has the teardrop in the same direction as the delivered part

#### Scenario: Orientation is out of date

- **WHEN** the recorded script hash of the accepted orientation differs from the part script
- **THEN** no file is written, the error type is `orientation_stale`, and the hint says to re-run print orientation

### Requirement: Unusable gauges are refused

The command SHALL write no file and SHALL return a typed error with a hint when the box misses the part (`gauge_empty`), when the cut leaves more than one loose piece (`gauge_disconnected`), when the resulting solid is not valid (`gauge_invalid`), or when the interface has no `position_mm` or no size (`interface_not_measurable`).

#### Scenario: Slot between two walls

- **WHEN** the box contains two walls of a slot but not the floor that joins them
- **THEN** the error type is `gauge_disconnected` and the hint suggests a larger `--margin`

#### Scenario: Larger margin joins the walls

- **WHEN** the same gauge is cut with a margin that reaches the floor
- **THEN** one connected gauge is written

#### Scenario: Interface without a size

- **WHEN** the interface has neither `diameter_mm` nor `size_mm`
- **THEN** the error type is `interface_not_measurable` and the hint names the missing field

### Requirement: Selection mistakes are named

An unknown part SHALL be reported as `part_not_found` and an unknown interface as `interface_not_found`, each listing the valid choices. For a part with several unions the union SHALL be given with `--union`; a missing or unknown one SHALL be reported as `union_required` with the union ids.

#### Scenario: Misspelled interface

- **WHEN** `cut housing bearing` is run and the part's only interface is `bearing_seat`
- **THEN** the error type is `interface_not_found` and the message lists `bearing_seat`

#### Scenario: Part with two unions

- **WHEN** a gauge is cut from a two-union part without `--union`
- **THEN** the error type is `union_required` and the message lists both union ids

### Requirement: Cut reports what was written

`cut` SHALL print one JSON object with `success`, `errors`, `warnings`, `file`, `clearance_mm`, `bbox_mm` and `volume_fraction` (gauge volume divided by part volume), and SHALL exit 0 on success and 1 on failure. A gauge of more than half the part's volume SHALL still be written, with a `gauge_not_small` warning. The file SHALL be `out/gauge/<union_id>_<interface>` in the profile's preferred format.

#### Scenario: Normal cut

- **WHEN** the profile prefers `3mf` and a gauge is cut for `bearing_seat` of `housing`
- **THEN** `out/gauge/housing_bearing_seat.3mf` exists, `file` names it, and the exit code is 0

#### Scenario: Gauge nearly as large as the part

- **WHEN** the gauge has 70% of the part's volume
- **THEN** the file is written and `warnings` contains `gauge_not_small`

#### Scenario: Part script prints text

- **WHEN** the part script writes to standard output
- **THEN** standard output still holds only the JSON object

### Requirement: Suggestions name only expensive parts with a declared fit

`src/fit_gauge.py suggest` SHALL list each interface that has `clearance_mm`, `position_mm` and a size, is not a `clearance_opening`, and belongs to a part whose estimated weight in its quality-gate report is at least 50 g. It SHALL NOT list interfaces of a `copy_of` part, nor any interface when `design_intent` is `cad`. It SHALL NOT run a part script.

#### Scenario: Heavy part with a bearing seat

- **WHEN** the gate reports 180 g for `housing` and its `bearing_seat` declares `clearance_mm`
- **THEN** the suggestion names `housing`, `bearing_seat`, the clearance and 180 g

#### Scenario: Press fit with zero clearance

- **WHEN** an interface on a heavy part declares `clearance_mm: 0`
- **THEN** it is listed

#### Scenario: Light part

- **WHEN** the gate reports 12 g for the part
- **THEN** none of its interfaces are listed

#### Scenario: Nominal CAD model

- **WHEN** the plan's `design_intent` is `cad`
- **THEN** the list is empty

### Requirement: Suggestions report what could not be judged

`suggest` SHALL list under `skipped`, with a reason, each part that has a fit interface but no weight in a quality-gate report, and each fit interface of an expensive part that lacks `position_mm` or a size. Skipped entries SHALL NOT make the command fail.

#### Scenario: No gate report

- **WHEN** a part with a fit interface has no `build/<union_id>.quality_gate.json`
- **THEN** the part appears under `skipped` with that reason and the exit code is 0

#### Scenario: Fit interface without a position

- **WHEN** a heavy part has an interface with `clearance_mm` but no `position_mm`
- **THEN** the interface appears under `skipped`, naming the missing field

### Requirement: The gauge is offered, not imposed

Phase 4 SHALL run `suggest` on delivery and, when it lists anything, SHALL offer a gauge for the named interfaces as a print to make before the full part. It SHALL cut a gauge only after the user agrees or asks for one, SHALL NOT delay or withhold the delivery for it, and SHALL NOT repeat an offer the user declined. A gauge the user asks for SHALL be cut whether or not it was suggested.

#### Scenario: Suggestion present

- **WHEN** `suggest` lists the bearing seat
- **THEN** the delivery report offers a gauge for it, and no gauge file exists until the user agrees

#### Scenario: Nothing to suggest

- **WHEN** `suggest` lists nothing
- **THEN** the delivery report does not mention a gauge

#### Scenario: User asks for a gauge of a light part

- **WHEN** the user asks for a gauge of an interface that was not suggested
- **THEN** it is cut

### Requirement: A gauge result corrects the design

A fit problem the user reports from a gauge SHALL be handled as a post-delivery correction: it changes the value that owns the clearance (`parameters.py` or the plan), and the part is rebuilt from it. The gauge file SHALL NOT be edited. A new gauge SHALL be cut only after the corrected part is accepted and its orientation is current.

#### Scenario: Seat too tight

- **WHEN** the user reports that the bearing does not go into the gauge
- **THEN** the correction is logged, the owning clearance value is raised, the part is rebuilt through the correction flow, and a new gauge is offered

#### Scenario: Gauge fits

- **WHEN** the user reports that the gauge fits
- **THEN** no design value changes and the delivered files stay as they are
