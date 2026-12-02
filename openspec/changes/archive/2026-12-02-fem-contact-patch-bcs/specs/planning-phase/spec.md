## ADDED Requirements

### Requirement: Load-case anchor interfaces declare an axis

An `interfaces[]` entry MAY declare `axis`, a 3-component direction in the part's build
pose: the bore axis of a round (`diameter_mm`) interface, or the outward normal of the
flat face a rectangular (`size_mm`) interface contacts. Plan validation SHALL accept an
interface with or without `axis`, and SHALL reject an `axis` that is not exactly three
numbers. The planning prompt SHALL instruct the planner to declare `axis`, together with
`position_mm` and `diameter_mm` or `size_mm`, on every interface named by a part's
`load.applied_at` or `load.grounded_at`.

#### Scenario: Interface with an axis validates
- **WHEN** a part's interface declares `axis: [0, 0, 1]`
- **THEN** plan validation accepts it

#### Scenario: Malformed axis is rejected
- **WHEN** an interface declares `axis: [0, 1]`
- **THEN** plan validation reports a schema error for that interface

#### Scenario: Interface without an axis is unchanged
- **WHEN** an interface declares no `axis`
- **THEN** plan validation accepts it and every check other than the FEM advisor behaves
  as before
