# Proposal

## Why

When a part has to fit a real object, a guessed dimension builds, passes every check and prints wrong. The Phase 1 dimension table and `parameters.py` are two copies of the same numbers, the second transcribed from the first, and once the design is built nothing says which values were guesses. This is the measured reference card item of [issue #437](https://github.com/crjeder/cq-design/issues/437), done inside `parameters.py` instead of in separate card files.

## What Changes

- `parameters.py` is written before the Phase 1 checkpoint, and the dimension table shown to the user is its rows. Corrections edit the file.
- Each constant's comment says how the value was obtained: `# user: caliper at grip`, `# researched: <url>`, `# assumed: <basis>`.
- A dimension of a real object that no source gives is asked of the user. A guess is written only if they approve it.
- The quality gate warns about every `assumed` constant, and about a `user` or `researched` constant that does not say how. Neither fails the gate.

Not included: card files or any second store of dimensions. Postponed (issue #437 stays open): phone scans, two-way deviation reports, check-justified 3MF print settings. Slicer print time and filament use are dropped per the issue comment.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `parameters-provenance-check`: new advisory findings for guessed values and for values without provenance detail.
- `dimension-validation-checkpoint`: the table is shown from `parameters.py`, which exists before approval; real-object dimensions are asked, not assumed silently.

## Impact

- `src/quality_gate.py`
- `skill/phase1_requirements.md`, `skill/resume.md`, `prompts/planning.md`, `reference/scripts.md`
- No new file format or dependency. Existing projects keep building; bare `# user` tags get a warning.
