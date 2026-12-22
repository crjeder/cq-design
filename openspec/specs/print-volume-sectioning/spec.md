# print-volume-sectioning Specification

## Purpose

Fit each planned part to the printer's build volume during planning, so an object larger than
the bed is split into jointed sections before any part script is written, instead of failing
the posed-part check after it is built.

## Requirements

### Requirement: Planning checks each part against the build volume
When the printer profile beside the plan declares `build_volume_mm`, plan validation SHALL
test every part's `dimensions` (`w_mm`, `d_mm`, `h_mm`) against the volume. A part fits when
its three extents, taken in some axis-aligned order, are each no larger than the matching
`x`, `y`, `z` limit. A part that fits no order is oversize, and validation SHALL report it
with the part id, its dimensions and the volume.

#### Scenario: Part taller than the Z limit
- **WHEN** a part is 300 x 40 x 40 mm and `build_volume_mm` is 250 x 250 x 250
- **THEN** validation fails naming that part, its dimensions and the volume

#### Scenario: Part that fits rotated
- **WHEN** a part is 40 x 300 x 40 mm and `build_volume_mm` is 250 x 250 x 310
- **THEN** validation passes for that part, since an axis-aligned order fits

#### Scenario: No profile or no volume
- **WHEN** no `profile.json` sits beside the plan, or it has no `build_volume_mm`
- **THEN** the fit check is skipped and validation output is otherwise unchanged

### Requirement: Oversize objects are split into sections
The planning prompt SHALL instruct the planner to split every oversize part into sections
that each fit the build volume. Each section SHALL be its own `parts[]` entry with its own
`dimensions`, and the sections SHALL be joined through existing joint blocks (for example
dowel, finger, dovetail or tenon) placed on the cut faces. The planner SHALL record each cut
plane and the assembly order in `planning_notes`.

#### Scenario: Oversize enclosure is cut in two
- **WHEN** a 300 mm long enclosure body is requested and the volume is 250 mm in X
- **THEN** the plan contains two section parts, each at most 250 mm in X, joined by a joint
  block on the shared cut face, and `planning_notes` states the cut plane and the assembly
  order

#### Scenario: Plan with every section fitting validates
- **WHEN** the sections of a split object each fit the volume
- **THEN** the build-volume fit check passes for all of them

### Requirement: Sections are not a new plan object
A split object SHALL be expressed only with the existing `parts[]`, `interfaces`,
`blocks_needed` and `joints` fields, plus the `sections` list of an `acceptance_bindings`
entry when acceptance statements cover it. The plan schema SHALL NOT gain a sectioning or
cut object, and a plan with no oversize part SHALL validate exactly as before.

#### Scenario: Unsplit plan unchanged
- **WHEN** every part fits the build volume
- **THEN** validation output is identical to a plan validated before this capability
