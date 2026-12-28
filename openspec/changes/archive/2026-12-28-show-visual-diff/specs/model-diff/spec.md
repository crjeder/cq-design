# Spec Delta

## MODIFIED Requirements

### Requirement: Diff preview image
With `--png <path>`, the tool SHALL write one image with three columns: Previous (A), New (B) with coloured faces, and a close-up of New framed on the coloured faces. Each column SHALL be drawn from two opposite directions that together show all six sides. Previous and New SHALL share one scale and position per direction.

#### Scenario: PNG written
- **WHEN** `--png out.png` is passed for two differing models
- **THEN** `out.png` exists and `png` in the JSON is its path

#### Scenario: Small change on a large part
- **WHEN** B is a 60 x 40 x 20 mm block with a 3 x 3 mm boss added on top
- **THEN** the close-up shows the boss larger than the New column does

#### Scenario: Identical models
- **WHEN** `--png` is passed for two identical models
- **THEN** the image is written, contains no red or green model pixels and has no close-up

## ADDED Requirements

### Requirement: Faces are coloured by lost or gained volume
A face of B SHALL be red where it lies inside A (the part lost volume there), green where it lies outside A (the part gained volume there), and gray where it lies on A's surface. A face that is only partly changed SHALL be split at the border of the change.

#### Scenario: Pocket in the underside
- **WHEN** B is A with a pocket cut into its bottom face
- **THEN** the pocket's walls and floor are red in the view from below and the rest of the part is gray

#### Scenario: Boss added
- **WHEN** B is a 60 x 40 x 20 mm block with a 3 x 3 mm boss added on top
- **THEN** the boss faces are green and the rest of the part is gray

#### Scenario: Boss removed
- **WHEN** A has a boss on its flat top face and B does not
- **THEN** only the spot where the boss stood is red and the rest of that top face is gray

### Requirement: Coloured 3D file
With `--glb <path>`, the tool SHALL write B as a binary glTF file whose faces carry the same red, green and gray as the image, with no colour blending across face borders, turned so that the part's +Z points up in a glTF viewer. The JSON SHALL always carry `glb`: the path when written, otherwise null.

#### Scenario: File written
- **WHEN** `--glb out.glb` is passed for a block with one pocket and one new boss
- **THEN** `out.glb` loads with exactly three colours, and its height along the glTF up axis is B's Z size

#### Scenario: Not requested
- **WHEN** `--glb` is not passed
- **THEN** `glb` is null and the other JSON keys keep their values

### Requirement: Hidden changes show through the part
Coloured faces that are covered by other faces in a view SHALL be drawn through them in a paler tint, so that every coloured face can be found in both directions.

#### Scenario: Internal cavity
- **WHEN** B is A with a closed cavity inside
- **THEN** the New column contains pale red pixels where the cavity is, in both directions

### Requirement: Re-meshing noise is not drawn as a change
A face that lies within 0.05 mm of the other model's surface SHALL be gray in the image and the 3D file. The volumes and checks in the JSON SHALL keep counting all material. When the models differ but every difference is below that limit, the caption SHALL say so.

#### Scenario: Hole through a curved wall
- **WHEN** B is a tube with a cross hole added, so that the tube wall is meshed differently
- **THEN** the wall of the hole is red and the tube wall away from the hole is gray

#### Scenario: Only noise
- **WHEN** two meshes of the same tube differ only in their triangulation
- **THEN** no face is coloured and the caption states that all differences are below 0.05 mm

### Requirement: Image explains itself
The image SHALL label each column and each viewing direction, using compass terms (never "front", "left" or "right"), and carry a caption with the meaning of the colours and pale tints, the removed and added volume in mm3, and the change of the outer size when it is at least 0.05 mm. When material was removed without leaving a face on B, the caption SHALL say that it is visible only in the Previous column.

#### Scenario: Caption of a removal
- **WHEN** B is A with 2100 mm3 removed and the outer size unchanged
- **THEN** the caption gives 2100 mm3 removed and 0 mm3 added and mentions no size change

#### Scenario: Loose body removed
- **WHEN** A is a block plus a separate small cube and B is the block alone
- **THEN** no face is red, and the caption gives the removed volume and points to the Previous column

### Requirement: Both versions are drawn when the comparison fails
When both meshes load but the comparison fails with `not_watertight` or `boolean_failed`, the tool SHALL still write the image with the Previous and New columns, uncoloured, and set `png`. `glb` SHALL be null, `success` SHALL stay false, the typed error SHALL stay in `errors` and the exit code SHALL stay 1.

#### Scenario: Open mesh
- **WHEN** A is not watertight and `--png out.png` is passed
- **THEN** `out.png` shows both versions in gray, `png` is its path, `errors` has `not_watertight` and the exit code is 1

#### Scenario: Unreadable file
- **WHEN** one of the files cannot be loaded
- **THEN** no image is written and `png` is null
