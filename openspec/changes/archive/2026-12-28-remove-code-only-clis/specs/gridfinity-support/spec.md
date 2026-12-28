## MODIFIED Requirements

### Requirement: Gridfinity conformance is checked deterministically, not visually

The system SHALL provide `run_gridfinity_check` in `src/gridfinity_check.py`, which re-runs a part script and returns findings in the shared quality-gate issue contract plus a `detected` block naming how the part was read (kind, grid size, height units, lip). It SHALL check, as blocking errors: the underside resting on the bed (`gridfinity_bed_offset`), the footprint on the 42 mm grid (`gridfinity_footprint`), the body height on the 7 mm module (`gridfinity_height`), the foot profile's width at three heights and one foot pad per cell (`gridfinity_base_profile`), and interference-free mating against reference standard geometry (`gridfinity_mate`). The module SHALL have no command-line entry point.

The check SHALL run as a quality-gate stage scoped automatically to part scripts that use a Gridfinity block, and SHALL degrade to a `check_skipped` warning — never a false failure — when the script cannot be loaded.

#### Scenario: A standard bin passes
- **WHEN** the check runs on a part built with `gridfinity_bin`
- **THEN** it returns no issues

#### Scenario: A hand-modelled bin is rejected with the failing dimension named
- **WHEN** the check runs on a plain rounded box on a 42 mm footprint with no foot profile
- **THEN** it returns `gridfinity_footprint`, `gridfinity_base_profile`, and `gridfinity_mate` errors naming the measured and expected values

#### Scenario: Non-Gridfinity parts are unaffected
- **WHEN** the quality gate runs on a part script that uses no Gridfinity block
- **THEN** the Gridfinity stage contributes no issues and does no geometry work

#### Scenario: Interior features are not mistaken for a broken lip
- **WHEN** a bin carries dividers or a label shelf reaching the wall top
- **THEN** the stacking check considers only material above the body top, so those features are not reported as stacking interference
