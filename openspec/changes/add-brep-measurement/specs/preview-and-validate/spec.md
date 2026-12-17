# Spec Delta

## MODIFIED Requirements

### Requirement: Wrapper JSON includes geometry metrics
The wrapper SHALL include a `geometry` object in its JSON output whenever a model script runs successfully and produces geometry (regardless of whether `--preview` is set).

The `geometry` object SHALL contain:
- `bbox`: object with `x_mm`, `y_mm`, `z_mm` (exact B-rep bounding box extents, rounded to 0.01 mm)
- `volume_cm3`: number (B-rep volume in cubic centimetres)
- `weight_g`: number (estimated weight at PLA density 1.24 g/cm3)
- `face_count`: integer (number of mesh triangles)

When the B-rep values are unavailable (the script wrote its own STL and no solid was returned), the wrapper SHALL fall back to the STL for `bbox`, `volume_cm3` and `weight_g`.

#### Scenario: Successful run without preview
- **WHEN** `run_cadquery_model.py model.py` is called without `--preview`
- **THEN** JSON output contains a populated `geometry` object alongside `success: true`

#### Scenario: Bbox and volume are exact
- **WHEN** the script returns a 20 mm cube
- **THEN** `geometry.bbox` is 20.0 on each axis and `volume_cm3` is 8.0

#### Scenario: Failed run
- **WHEN** the model script exits non-zero
- **THEN** `geometry` is `null` in the JSON output
