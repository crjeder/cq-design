## RENAMED Requirements

- FROM: `### Requirement: Filament slots are expressed as base materials`
- TO: `### Requirement: Filament slots are expressed as Materials-extension color groups`

## MODIFIED Requirements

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
