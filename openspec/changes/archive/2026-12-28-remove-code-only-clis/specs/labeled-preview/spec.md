## REMOVED Requirements

### Requirement: Design-pose STL export from the build script
**Reason**: The export no longer writes `design.stl` / `design.features.json` or has a CLI; it hands the shape and records to the renderer in memory.
**Migration**: See the added requirement "Design-pose export returns shape and features in memory".

## ADDED Requirements

### Requirement: Design-pose export returns shape and features in memory
The system SHALL provide `export_design_stl.export_design_stl(script)` that runs the project's build script, takes its `result`, and returns, in memory, the designed-pose shape (the build pose, before print-pose rotation) and the per-stage feature records (operation, delta bbox, delta centroid, delta volume, per stage label recorded during the build) together with `success` and `errors`. A `dict[str, Workplane]` result SHALL be returned as one compound. It SHALL tessellate with tolerance 0.05 mm and angular tolerance 0.1 rad when a mesh is requested. It SHALL NOT write an `.stl` file or a `.features.json` file, and the module SHALL have no command-line entry point. On failure `success` is false and `errors` is non-empty.

#### Scenario: Export returns shape and feature records
- **WHEN** `export_design_stl("build/holder.py")` runs on a script whose stages are labeled `base_shape` and `hinge_web`
- **THEN** the returned records list both labels with bbox, centroid and operation, and no file is written next to the script or in `preview/`

#### Scenario: Script without a result
- **WHEN** the build script finishes without assigning `result`
- **THEN** the call returns `success: false` and an error naming the missing variable

#### Scenario: Stage recorder is off outside the export
- **WHEN** a build script runs through `run_cadquery_model.py` without the export
- **THEN** `cq_verify` records nothing and its return values and errors are unchanged

## MODIFIED Requirements

### Requirement: Labeled preview shows feature names on five views
The system SHALL provide `render_labeled.render_labeled(mesh, features, out_png, ...)` that takes the in-memory mesh and feature records from the export and writes `preview/<script_stem>_preview_labeled.png`. The image SHALL contain five panels in this order: viewed from South, viewed from above, viewed from below (inner faces, Y flipped), isometric, viewed from West, each rendered orthographically with the numpy z-buffer rasterizer. Each feature SHALL be drawn as its name in a coloured box with a leader line to an anchor dot on the part, using one colour per feature. A footer SHALL state the bounding box (W x D x H mm), triangle count and the pose. The module SHALL have no command-line entry point. The PNG SHALL record the source script hash so the build can skip an unchanged part without any other sidecar file.

#### Scenario: Five panels with labels
- **WHEN** the renderer runs on a part with 11 labeled features
- **THEN** the PNG is valid, contains the five panels, and every visible feature has a name label with a leader line in at least one panel

#### Scenario: Compass panel names
- **WHEN** the panels are titled
- **THEN** titles use the compass convention (South, West, above, below) and none contains "Front", "Left", "left" or "right"

#### Scenario: Headless rendering
- **WHEN** the renderer runs with no display server and no GPU
- **THEN** it succeeds and imports no OpenGL, EGL or pyrender module

#### Scenario: Unchanged part is not re-rendered
- **WHEN** the build runs twice and the part script is unchanged
- **THEN** the second run does not execute the script and the PNG is untouched
