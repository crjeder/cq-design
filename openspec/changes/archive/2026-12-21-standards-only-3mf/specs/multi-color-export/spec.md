## MODIFIED Requirements

### Requirement: Unions may declare a filament slot

A `unions` entry MAY carry an optional integer `filament` >= 1, the 1-based filament
slot the union is meant to be printed with. `model.3mf` SHALL record the slot as a Materials-extension colour group
(see `3mf-spec-conformance`); the slicer decides how colours map to extruders.
The exporter SHALL NOT check `filament` against any printer or slicer slot count.

#### Scenario: Non-positive filament is rejected
- **WHEN** a union declares `filament: 0`
- **THEN** schema validation rejects the plan

#### Scenario: Large slot numbers pass through
- **WHEN** a union declares `filament: 9`
- **THEN** the plan validates and `9` is written as that body's colour group

### Requirement: Unions may be grouped into one multi-body slicer object

A `unions` entry in `BUILD_PLAN.json` MAY carry an optional `object` string. Unions that
share the same `object` value SHALL be exported as the bodies of a single 3MF object. Unions
without `object` SHALL each remain their own object. A member with no `plate` of its own and
no part-level `plate` SHALL default to the `object` id as its plate, so a group is fused onto
one plate in the STL output. Plan validation SHALL reject a plan in which the members of one
`object` come from different parts or resolve to different plates, and SHALL reject an
`object` group with fewer than two members.

#### Scenario: Two unions form one object
- **WHEN** a part declares `unions: [{id: "body", object: "knob", filament: 1}, {id: "ring", object: "knob", filament: 2}]`
- **THEN** the plan validates and `body` and `ring` are exported as two bodies of one object, named from the part's `description` like any other 3MF object, with bodies named `body` and `ring`

#### Scenario: Members from different parts are rejected
- **WHEN** two unions share `object: "knob"` but are declared by different parts
- **THEN** plan validation reports a structured error naming the object and both parts

#### Scenario: Members on different plates are rejected
- **WHEN** two unions share an `object` but declare different `plate` values
- **THEN** plan validation reports a structured error naming the object and both plates

#### Scenario: Single-member group is rejected
- **WHEN** exactly one union carries `object: "knob"`
- **THEN** plan validation reports a structured error naming the object

#### Scenario: Plans without the fields are unchanged
- **WHEN** no union declares `object` or `filament`
- **THEN** validation and export behave exactly as before this change

## ADDED Requirements

### Requirement: Grouped objects are written as Production-extension components

Each `object` group SHALL be one root `<object>` whose `<components>` reference one sub-object
per member, each mesh in its own `3D/Objects/object_<n>.model` via `p:path`, with the
production namespace in `requiredextensions` and a relationship per file. Members SHALL keep
their relative assembled pose. Every ungrouped union SHALL be an inline mesh object.

#### Scenario: Member meshes live in separate object files
- **WHEN** a model with `body` (filament 1) and `ring` (filament 2) in one `object` is built with `--formats 3mf`
- **THEN** the root model's grouped object holds only `<components>`, and each referenced mesh is in its own `3D/Objects/object_<n>.model` with zero non-manifold edges

#### Scenario: Ungrouped unions stay inline
- **WHEN** a union declares no `object`, with or without a `filament`
- **THEN** it is written as an inline single-mesh object with a `p:UUID` when the production namespace is declared

## REMOVED Requirements

### Requirement: Grouped objects are written in the Bambu project-3MF layout
**Reason**: The layout existed to carry per-part `extruder` metadata in the vendor `Metadata/model_settings.config`, which is no longer written. The component structure is retained under a vendor-neutral requirement.
**Migration**: Use "Grouped objects are written as Production-extension components"; set extruders and plates in the slicer.

### Requirement: The 3MF identifies itself as a Bambu project file
**Reason**: `Application = BambuStudio-*` misidentifies the producer and does not achieve plate placement; OrcaSlicer applies plate data only when a `project_settings.config` is also present, and it shows an "older version" dialog on every open.
**Migration**: None; the file is imported as a generic 3MF. Arrange plates in the slicer.
