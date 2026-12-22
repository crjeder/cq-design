# Spec Delta

## MODIFIED Requirements

### Requirement: Sections are not a new plan object
A split object SHALL be expressed only with the existing `parts[]`, `interfaces`,
`blocks_needed` and `joints` fields, plus the `sections` list of an `acceptance_bindings`
entry when acceptance statements cover it. The plan schema SHALL NOT gain a sectioning or
cut object, and a plan with no oversize part SHALL validate exactly as before.

#### Scenario: Unsplit plan unchanged
- **WHEN** every part fits the build volume
- **THEN** validation output is identical to a plan validated before this capability
