# Spec Delta

## ADDED Requirements

### Requirement: check_failed is a non-blocking error type
A failed declarative check SHALL be reported as an `errors` entry with `type: "check_failed"`, `message` and `hint`. It SHALL NOT set `success` to false, with or without `--strict`.

#### Scenario: Failed check on an otherwise valid build
- **WHEN** the script exits 0 with a watertight result and one `CHECKS` entry fails
- **THEN** `success` is true and `errors` holds one `check_failed` entry
