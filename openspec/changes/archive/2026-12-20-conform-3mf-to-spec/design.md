# Design

## Context

See proposal.md. All writing is in `src/exporters/threemf_multi.py` (`write_named_3mf`,
`write_single_3mf`, `_write_zip`, `_model_settings_config`); `src/deliverables.py` builds the
`objects` list from `build.py`. Today shapes arrive already in print pose with the assembly
placement baked in, and the tessellation is welded per object (`_weld`).

Spec facts the design rests on (3MF Core 1.4, Materials 1.2.1, Production 1.2):
- Unprefixed metadata names are limited to Core Table 3-1 (Core 3.4.1).
- `<object>` with components must not carry `pid`/`pindex`; `type="model"` meshes need
  manifold, consistently oriented, outward triangles with distinct indices (Core 4, 4.1).
- Production: UUIDs on build, item, object, component are MUST; non-root models should have an
  empty build and are linked only through the referencing model's rels.
- Every OPC part needs a content type.
- Materials extension has `colorgroup`, `texture2d`, `compositematerials`, `multiproperties`;
  none apply without colour data. Core `basematerials` is enough to express slots.

Verified against the OrcaSlicer importer (`bbs_3mf.cpp`): the file is treated as a project
file only when `Application` starts with `BambuStudio-` or `OrcaSlicer-`, or an `OrcaSlicer`
tag parses; the tag's version becomes `file_version`, which Orca compares with its own.
Not verified: which exact condition shows the "older version" dialog, and what Orca does
with the build item transform on a multi-plate import (see Open Questions).

## Goals / Non-Goals

**Goals:**
- A package that passes a strict Core + Production + Materials check with no slicer-specific
  reading.
- A written invalid mesh is an error, not a slicer warning.
- Keep today's slicer behaviour (plate and extruder assignment) working.

**Non-Goals:**
- Texture, composite, multiproperties, beam lattice, slice, or any other extension.
- Real filament colours (no data in the plan or profile).
- Changing STL, STEP or tessellation tolerances.

## Decisions

1. **One writer, validation as a separate read-back function.** Fix `threemf_multi.py` in place
   and add `validate_3mf(path)` next to `count_nonmanifold_edges`, which parses the zip and
   returns typed errors. Alternative: a third-party validator (lib3mf) - rejected, a new
   native dependency for a check that is a few dozen lines on top of numpy.
2. **Slicer tags stay, as a named exception.** Orca matches `Application` and its version tag
   by literal unprefixed name, so a prefixed name would break plate assignment. Everything else
   moves to spec-defined or prefixed names. Alternative: drop the Bambu identification -
   rejected, it regresses plate and extruder import (multi-color-export).
3. **Local-frame meshes plus item transform.** Compute each object's pose from the baked
   shape (translation to the bbox min corner of the whole object) and emit it as the `<item>`
   `transform`; meshes use coordinates relative to that origin. Components keep their relative
   offsets. Alternative: keep baked coordinates and add an identity transform - rejected, does
   not fix negative coordinates and does not give slicers a placement to read.
4. **Deterministic UUIDs** via `uuid.uuid5` over a fixed namespace and `<object id>/<name>`,
   so rebuilds are byte-stable (matters for the build-artifact-freshness checks).
5. **Mesh checks on the welded index arrays.** After `_weld`, drop triangles with repeated
   indices, then compute edge direction pairing (each directed edge once, its reverse once) and
   the signed volume from the triangles. Failure raises a typed error with object name and rule;
   `build.py` surfaces it in its existing error list. The current `_nonmanifold_edges` count
   becomes one of these checks.
6. **Materials via core `basematerials`**, not the Materials extension: slot = one `<base>`
   (`name="Filament N"`). `displaycolor` is a fixed neutral palette, documented as display-only
   (Core 5.1 note). Extension `colorgroup` waits until the plan carries colours.
7. **Number format**: format with `f"{v:.6f}"` stripped of trailing zeros. Precision matches the
   existing 6 decimal weld key.
8. **`plate` metadata**: delete the unprefixed per-object `plate` entry rather than namespace
   it; `model_settings.config` carries the grouping, and no consumer is known to read the
   fallback. Alternative: a declared vendor namespace - kept as the fallback if a reader of the
   old key turns up.

## Risks / Trade-offs

- [Item transform changes how Orca places objects] -> check on a multi-plate sample in Orca and
  Snapmaker Orca before merging; keep baked-pose output behind one flag until verified.
- [Failing the export on a bad mesh blocks a build that used to "work"] -> the error names the
  object and rule; these meshes were already reported non-manifold by slicers.
- [Core only says SHOULD for the positive octant] -> not enforced; the transform reproduces the
  baked pose exactly, covered by the vertex-equivalence scenario.
- [Unknown cause of "older version"] -> the writer changes target spec violations first; the
  version tag is changed only after a reproduction (task 1.1), so we do not guess.

## Migration Plan

Pure output change; rebuild regenerates `model.3mf`. No data migration. Rollback: revert the
writer; no stored state depends on the package layout.

## Open Questions

- Which exact Orca condition raises the older-version dialog (the file's `Application` version
  vs. a missing `BambuStudio:3mfVersion` / `OrcaSlicer` tag)? Answered by task 1.1 before the
  version tag is touched; it can change one metadata value, not the specs.
- Does Orca place a BBL-flagged file's objects from the item transform or only from
  `model_settings.config`? Task 1.1 reproduces; the spec scenario (vertex equivalence) holds
  either way.
