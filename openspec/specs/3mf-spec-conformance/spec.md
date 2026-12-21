# 3mf-spec-conformance Specification

## Purpose

Define the structural rules the exported `model.3mf` package follows so that it is valid under the 3MF Core, Production and Materials and Properties specifications, independent of any slicer.

## Requirements

### Requirement: The package is a valid OPC container

Every part in `model.3mf` SHALL have a content type declared in `[Content_Types].xml`, either
by extension default or by override. The package SHALL contain a start-part relationship to
`/3D/3dmodel.model`, and every non-root model part SHALL be reachable through a relationship
from the model that references it and SHALL NOT be referenced from the package root
relationships. The package SHALL contain no part that is defined by a slicer rather than by the
3MF or OPC specifications.

#### Scenario: Every part has a content type
- **WHEN** any model is built with `--formats 3mf`
- **THEN** each zip entry other than `[Content_Types].xml` resolves to a declared content type

#### Scenario: Sub-models are not package roots
- **WHEN** the model contains a grouped object
- **THEN** `_rels/.rels` references only `/3D/3dmodel.model`, and `3D/_rels/3dmodel.model.rels` references each `/3D/Objects/object_<n>.model`

#### Scenario: No slicer-defined parts
- **WHEN** a model with unions on plates `a` and `b` and a filament is built
- **THEN** the zip contains no `Metadata/` entry

### Requirement: Model metadata follows the spec's naming rule

Unprefixed `<metadata>` names in `3D/3dmodel.model` SHALL be Core-defined (`Title`,
`Designer`, `Description`, `Copyright`, `LicenseTerms`, `Rating`, `CreationDate`,
`ModificationDate`, `Application`); any other name SHALL carry a prefix bound to a declared
namespace. `Application`, if present, SHALL NOT name a slicer. No name SHALL repeat. The model
SHALL carry `Title` and `CreationDate` (ISO 8601).

#### Scenario: No undefined unprefixed names
- **WHEN** any model is built with `--formats 3mf`
- **THEN** every unprefixed `<metadata name>` in the model, its objects and its items is a Core-defined name

#### Scenario: Generator does not claim a slicer
- **WHEN** any model is built with `--formats 3mf`
- **THEN** no `<metadata name="Application">` value starts with `BambuStudio-`, `OrcaSlicer-` or `Snapmaker_Orca-`

#### Scenario: Plate grouping is not an undefined unprefixed name
- **WHEN** a model with unions on plates `a` and `b` is built
- **THEN** no object, item or metadata in the package carries a plate assignment

### Requirement: Meshes satisfy the Core mesh rules or the export fails

For every object of type `model`, the written mesh SHALL have: three distinct vertex indices
in each triangle, every edge used by exactly two triangles in opposite directions,
outward-facing normals (positive signed volume), and at least four triangles. The writer
SHALL drop triangles whose indices collapse after vertex welding and SHALL then verify these
rules on the written index topology. If a rule still fails, the export SHALL report which
object failed and which rule, and SHALL NOT silently write the file.

#### Scenario: Welding never leaves a repeated index
- **WHEN** tessellation produces a triangle whose vertices weld to fewer than three distinct vertices
- **THEN** that triangle is not written

#### Scenario: Inside-out mesh is rejected
- **WHEN** a body's tessellation has negative signed volume
- **THEN** the export fails naming the object, rather than writing a mesh a consumer will print as a void

#### Scenario: Valid solid is accepted
- **WHEN** a closed solid with watertight tessellation is exported
- **THEN** the checks pass, with zero non-manifold edges and positive volume

### Requirement: Placement is carried by the build item transform

Each object's mesh SHALL be written in the object's own local frame, and its position on
the build plate SHALL be carried by the `<item>` `transform` (row-major, twelve numbers, last
column implicit), so that the transformed model equals the assembled print pose. Members of one
object SHALL keep their relative positions and SHALL NOT be moved relative to each other by
the item.

#### Scenario: Item transform reproduces the assembled pose
- **WHEN** a union has a non-zero assembly placement and is built with `--formats 3mf`
- **THEN** applying the item transform to the written mesh gives the same vertices as the previous baked-pose output, within 1e-6 mm

#### Scenario: Mesh is local to its object
- **WHEN** any model is built
- **THEN** the minimum X, Y and Z over each object's meshes are 0, and the item `transform` translation is the object's former minimum corner

### Requirement: Production extension identifiers are complete

When the root model declares the Production extension namespace, the `<build>` element, every
`<item>`, every `<object>` and every `<component>` SHALL carry a `p:UUID`, each a valid RFC 4122
UUID and unique within the package. UUIDs SHALL be derived deterministically from the
object's identity so rebuilding unchanged input produces identical bytes. Non-root
model parts SHALL have an empty `<build>` and SHALL reference only objects in their own file.

#### Scenario: All identifiers present
- **WHEN** a grouped object is built
- **THEN** the build, its item, the root object, each component and each sub-model object has a `p:UUID`

#### Scenario: Rebuild is byte-stable
- **WHEN** the same model is built twice without changes
- **THEN** the two `3D/3dmodel.model` parts are byte-identical

### Requirement: Filament slots are expressed as Materials-extension color groups

For every used filament slot the root model SHALL define one `m:colorgroup` (Materials
extension namespace, prefix `m`) holding exactly one `m:color` (`#RRGGBBAA`), and each mesh
object printed with that slot, inline or in a grouped object, SHALL reference its group by
`pid` with `pindex` 0. An `<object>` with `<components>` SHALL NOT carry `pid` or `pindex`.
The package SHALL carry no `basematerials` and no other extruder or filament assignment.

#### Scenario: Slot reference on the mesh object
- **WHEN** a body declares `filament: 2` inside a grouped object
- **THEN** its sub-model mesh object has `pid` resolving to the single-colour group for slot 2, and the root component object has neither `pid` nor `pindex`

#### Scenario: Slot reference on an inline object
- **WHEN** an ungrouped union declares `filament: 3`
- **THEN** it is an inline mesh object whose `pid` resolves to the single-colour group for slot 3

#### Scenario: Distinct slots get distinct groups
- **WHEN** four unions declare filaments 1 to 4
- **THEN** the root model has four `m:colorgroup` elements, each with one `m:color`, all colours different

#### Scenario: No materials without a filament
- **WHEN** no union declares a filament
- **THEN** no `m:colorgroup` element is written

### Requirement: Numbers are written in a plain decimal format

Vertex coordinates and transform values SHALL be written as locale-independent decimals with
a `.` separator and no exponent, with no more precision than the tessellation tolerance
supports.

#### Scenario: Tiny values avoid exponent notation
- **WHEN** a coordinate has magnitude below 1e-4
- **THEN** it is written without an `e` exponent

### Requirement: The written file is re-validated

After writing, the exporter SHALL re-open the package and verify the requirements above, and a
failure SHALL be reported as a typed error naming the violated rule, not as a warning.

#### Scenario: Violation is reported
- **WHEN** a written package breaks one of the rules above
- **THEN** the build reports an error entry naming that rule and the object
