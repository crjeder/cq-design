# brep-measurement Specification

## Purpose

Gives the builder and auditor exact B-rep measurements (distance, radius, diameter, bbox, volume, area) of the solid a script returns, so exact numbers are not estimated from previews or tessellation.

## Requirements

### Requirement: Exact measurement CLI
`src/measure_brep.py measure <script> --kind <kind>` SHALL run the script, take the `result` solid (or the union named by `--part` when `result` is a dict) and print one JSON object with `success`, `kind`, `value`, `unit` and `errors`. `kind` SHALL be one of `distance`, `radius`, `diameter`, `bbox`, `volume`, `area`. Values SHALL come from the B-rep, not a mesh. Exit code SHALL be 0 on success and 1 on any failure, with a typed entry (`type`, `message`, `hint`) in `errors`.

#### Scenario: Volume of a cube
- **WHEN** the script returns a 20 mm cube and `--kind volume` is given
- **THEN** `value` equals the solid's `Volume()` to 1e-6 and `unit` is `mm3`

#### Scenario: Bounding box
- **WHEN** `--kind bbox` is given for that cube
- **THEN** `value` holds `x_mm`, `y_mm`, `z_mm` of 20.0 each

#### Scenario: Script fails
- **WHEN** the script raises or has no `result`
- **THEN** `success` is false, exit code is 1 and `errors` has one typed entry

### Requirement: Faces are picked by point, never by index
`--a` and `--b` SHALL each be a build-pose point `x,y,z` that selects the face of the solid nearest that point. A selector SHALL NOT depend on OCC face order. `distance` takes two selectors and returns the minimum distance between the two faces. `radius` and `diameter` take `--a` and require a cylindrical or spherical face. `area` takes `--a` for one face; without `--a` it returns the total surface area.

#### Scenario: Distance between opposite faces
- **WHEN** `--kind distance --a 10,10,20 --b 10,10,0` is given for a 20 mm cube at the origin corner
- **THEN** `value` is 20.0

#### Scenario: Radius of a bore
- **WHEN** `--a` is a point on a cylindrical bore wall of radius 4
- **THEN** `radius` returns 4.0 and `diameter` returns 8.0

#### Scenario: Wrong surface type
- **WHEN** `--kind radius` is given with a point nearest a planar face
- **THEN** `success` is false with an error whose hint says the picked face is planar and to pick a point on the curved wall

### Requirement: Agents are told when to measure
`prompts/builder.md` and `prompts/audit.md` SHALL give the measure command and say to use it for exact distances, radii, areas and volumes instead of reading numbers off a preview.

#### Scenario: Prompts carry the command
- **WHEN** the builder and audit prompts are rendered
- **THEN** each contains a `measure_brep.py measure` command with the part's script path
