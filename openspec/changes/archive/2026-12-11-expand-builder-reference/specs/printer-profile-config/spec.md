# Spec Delta

## ADDED Requirements

### Requirement: Profile carries a snug fit clearance
The profile schema SHALL accept an optional `snug` number (minimum 0) in `fit_clearance_mm`, and `src/profile.default.json` SHALL set it. The planning prompt SHALL resolve a `snug` mating interface's `clearance_mm` from the profile value, with a built-in fallback when absent.

#### Scenario: Snug accepted
- **WHEN** a profile sets `fit_clearance_mm.snug`
- **THEN** profile validation passes and the planning prompt shows the value

#### Scenario: Older profile without snug
- **WHEN** a profile has `fit_clearance_mm` without `snug`
- **THEN** validation passes and the planner uses the built-in snug fallback

### Requirement: Profile carries a horizontal-hole allowance
The profile schema SHALL accept an optional `horizontal_hole_allowance_mm` number (minimum 0): the diameter added to a horizontal hole that must mate. `src/profile.default.json` SHALL set it, the planning render SHALL include it, and an Orca import SHALL NOT write it.

#### Scenario: Value reaches the planner
- **WHEN** a valid profile sets `horizontal_hole_allowance_mm`
- **THEN** the rendered planning prompt's profile block contains it

#### Scenario: Orca import leaves it alone
- **WHEN** an Orca import updates a profile that has `horizontal_hole_allowance_mm`
- **THEN** the value is unchanged
