# Spec Delta

## ADDED Requirements

### Requirement: The quality gate never rewrites a script

`quality_gate.py` SHALL NOT modify the part script, and SHALL NOT start a model call. `run_gate` SHALL have no `allow_fix` parameter and the CLI SHALL have no `--fix` flag. A run SHALL execute every check stage once and emit the report structure `passed`, `issues`, `print_recipe` (plus `delta` when `--previous` is given), with the same exit code rule as before: 0 when `passed`, 1 otherwise.

#### Scenario: Run reports without rewriting

- **WHEN** `quality_gate.py --script <part>.py --plan BUILD_PLAN.json` runs and a
  check emits a `severity: error` finding
- **THEN** the report lists the finding, the process exits non-zero, and the part
  script on disk is byte-identical to what it was before the run

#### Scenario: Removed flag fails loudly

- **WHEN** a caller passes the removed `--fix` or `--no-fix` flag
- **THEN** the CLI exits with an unrecognized-argument error rather than silently
  accepting it

#### Scenario: Report carries no fix round count

- **WHEN** the gate emits a report
- **THEN** the report has no `fix_rounds` key

## REMOVED Requirements

### Requirement: The quality gate is report-only by default

**Reason**: Replaced by "The quality gate never rewrites a script". Report-only is no longer a default that an opt-in flag can override; the opt-in is gone.

**Migration**: None. Callers that relied on the default see no change; callers that passed `--fix` or `--no-fix` get an unrecognized-argument error.

### Requirement: The cold-context fixer remains available

**Reason**: The fixer is a code-writing agent inside a deterministic check program. It ignores each finding's `action`, runs without the plan, renders or attempt history, and duplicates the builder-resume repair path that Phase 3 already owns.

**Migration**: Callers route findings by `action` as in "Gate findings route into the caller's fix path": for `fix`, resume the part's builder with the finding's `type`, `message` and `hint`. Standalone users apply the report's `hint` per finding. The `models.fix_loop` role is removed with it.
