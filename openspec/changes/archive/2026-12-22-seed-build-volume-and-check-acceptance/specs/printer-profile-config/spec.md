# Spec Delta

## ADDED Requirements

### Requirement: Default profile declares a build volume
`src/profile.default.json` SHALL set `build_volume_mm` to the build volume of the printer it
names, 270 x 270 x 270 mm for the Snapmaker U1. Seeding SHALL NOT change an existing
`profile.json`.

#### Scenario: Freshly seeded project
- **WHEN** `init` seeds a directory with no `profile.json`
- **THEN** the new profile validates and declares `build_volume_mm` 270 x 270 x 270

#### Scenario: Existing profile
- **WHEN** `init` runs in a directory whose `profile.json` has no `build_volume_mm`
- **THEN** the file is left unchanged
