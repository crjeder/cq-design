## ADDED Requirements

### Requirement: Geometry-changing fix rounds re-view the edited feature

After a `fix` round that changed a part's geometry and was kept, the builder SHALL render
and inspect the edited feature with `--feature` / `--detail` views. The auditor SHALL be
re-run only when the part has a `visual`-kind acceptance statement or the builder reports a
mismatch. A reverted round or a `re_export` round SHALL NOT trigger a re-view.

#### Scenario: Kept geometry fix is re-viewed
- **WHEN** a `fix` round is kept and its edit changed geometry
- **THEN** the builder views the edited feature and reports any `visual_mismatch` before the gate is accepted

#### Scenario: Reverted or export-only round skips re-view
- **WHEN** a round is reverted to `accepted`, or its action is `re_export`
- **THEN** no re-view is performed
