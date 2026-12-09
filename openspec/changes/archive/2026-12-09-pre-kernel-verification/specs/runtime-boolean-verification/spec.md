# Spec Delta

## ADDED Requirements

### Requirement: In-script helper checks a cut depth before the kernel

`cq_verify` SHALL provide `check_cut_depth(body, depth, axis, label="")` that measures the
extent of `body` along `axis` from the cut face on that side and raises a marked
`RuntimeError` `[cq-verify:cut_depth:<label>]` when `depth` is greater than or equal to that
extent. The error detail SHALL report the requested depth, the body extent, and the axis.
On success the helper SHALL return `body` unchanged without calling the kernel's cut.

#### Scenario: Cut deeper than the body

- **WHEN** a script calls `check_cut_depth(box(20, 20, 5), 6, "Z", "pocket")`
- **THEN** the helper raises `RuntimeError` marked `cut_depth` naming `pocket` and reporting
  a 5.00 mm extent

#### Scenario: Cut within the body

- **WHEN** a script calls `check_cut_depth(box(20, 20, 5), 2, "Z", "pocket")`
- **THEN** the helper returns the same `body` object

---

### Requirement: In-script helper checks a hole stays on its face before the kernel

`cq_verify` SHALL provide `check_hole_on_face(body, center, diameter, face_selector, label="")`
that tests the hole circle against the bounds of the planar face matched by `face_selector`.
It SHALL raise a marked `RuntimeError` `[cq-verify:hole_outside_face:<label>]` when any part
of the circle lies outside those bounds, reporting the centre, diameter, and face bounds.
On success it SHALL return `body` unchanged.

#### Scenario: Hole overhangs the face edge

- **WHEN** a script calls `check_hole_on_face(box(20, 20, 5), (9, 0), 4, ">Z", "mount")`
- **THEN** the helper raises `RuntimeError` marked `hole_outside_face` naming `mount`

#### Scenario: Hole inside the face

- **WHEN** a script calls `check_hole_on_face(box(20, 20, 5), (0, 0), 4, ">Z", "mount")`
- **THEN** the helper returns the same `body` object

---

## MODIFIED Requirements

### Requirement: Wrapper maps pre-kernel predicate failures to typed errors

`run_cadquery_model.py` SHALL register `fillet_radius`, `chamfer_size`, `thin_ligament`,
`cut_depth`, and `hole_outside_face` in `_VERIFY_HINTS`, so a marked failure becomes an
`errors` entry with that `type`, the `label`, the detail as `message`, and a non-empty
`hint`, instead of an `occ_exception`.

#### Scenario: Over-large fillet in a script

- **WHEN** a part script calls `check_fillet` with a radius above the limit before its
  `.fillet()` call and is run through `run_cadquery_model.py`
- **THEN** the JSON has `success: false` and `errors[0].type == "fillet_radius"` with a
  non-empty `hint`, and no `occ_exception` entry

#### Scenario: Marker strings classify

- **WHEN** stderr ends with `RuntimeError: [cq-verify:<kind>:x] detail` for each of
  the five kinds
- **THEN** `_translate_stderr` returns one entry whose `type` is that kind
