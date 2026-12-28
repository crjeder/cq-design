# Proposal

## Why

Issue #506: a part whose job is to fit something (bearing seat, screw boss, slot for a bought item) is only tested by printing all of it, so a wrong clearance is found after hours of printing. cq-design has no way to print just the risky interface first.

## What Changes

- New command `fit_gauge.py cut`: cuts a small gauge out of the finished part around one `interfaces[]` entry and writes it to `out/gauge/` in the profile's preferred format. The gauge is a piece of the part's own solid, in the part's accepted print orientation, so its fit surfaces are the part's.
- New command `fit_gauge.py suggest`: lists the interfaces for which a gauge is worth offering, meaning a fit interface (one with a `clearance_mm`) on a part of 50 g or more.
- Phase 4 runs `suggest` after the model files are written and, when the list is not empty, offers the gauge in the delivery report. Nothing is cut unless the user says yes.
- What the user reports after the test print is handled as a normal correction of the plan or `parameters.py`. The gauge itself is never edited; it is cut again from the corrected part.

Non-goals:
- Printer and filament calibration (#329), and writing a gauge result back to the profile's `fit_clearance_mm`.
- A ladder of several clearances on one gauge, or a matching counterpart (pin, dummy bearing).
- Fits between two bodies printed in place together: a gauge holds one body.
- A quality-gate finding or a pipeline milestone. The gauge is optional and blocks nothing.

## Capabilities

### New Capabilities

- `fit-gauge`: when a gauge is suggested, how it is cut from the finished part, when cutting is refused, and how its result flows back into the plan.

### Modified Capabilities

None. A gauge result uses the existing rule in `skill-post-delivery-correction-rule` unchanged.

## Impact

- Code: new `src/fit_gauge.py`; two entries (Bash, PowerShell) in `src/skill_permissions.json`. No existing script, JSON contract or schema changes.
- Prompts: `skill/phase4_deliver.md`.
- Docs: `reference/scripts.md`, `FILES.md`, `README.md`, `SYMBOLS.md`.
- Tests: new `tests/test_fit_gauge.py`.
- New project files: `out/gauge/<union_id>_<interface>.<ext>`.
- Dependencies: none added. The three projects named in the issue are sources of ideas only; no code is copied.
- The open change `assemble-in-process` removes the `write_assembly.py` CLI. This change uses only its `load_part_unions` function, so the two can land in either order as long as that function stays.
