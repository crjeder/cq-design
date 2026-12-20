# Proposal

## Why

The 3MF files `build.py` writes break rules the 3MF Core spec (v1.4) marks MUST, and
OrcaSlicer / Snapmaker Orca react badly: they warn that the file was saved by an older
version and ignore the placement (see GitHub issue "3mf file format errors"). Making the
package strictly valid removes the spec violations as a cause and lets a spec-checking
consumer (3MF Viewer, lib3mf, the consortium validator) open the file without errors.

## What Changes

Audit of `src/exporters/threemf_multi.py` against the Core spec, the Materials and
Properties extension (v1.2.1) and, because the writer already requires it, the Production
extension:

- **OPC package**: `[Content_Types].xml` has no entry for `Metadata/model_settings.config`,
  so the package is invalid OPC (every part needs a content type). Add one.
- **Metadata** (Core 3.4.1): `<metadata name="plate">` is unprefixed but not a spec-defined
  name; unprefixed names are restricted to Table 3-1. Drop it from the object, or declare a
  vendor namespace for it. The slicer-required names (`Application`, and the slicer version
  tag) stay as a documented compatibility exception. Add the well-known `Title` and
  `CreationDate` metadata.
- **Mesh validity** (Core 4.1, 4.1.4.1): the writer counts non-manifold edges after
  welding but never repairs them, never checks orientation or sign of volume, and welding at
  1e-6 can collapse a triangle to repeated vertex indices (`v1`,`v2`,`v3` MUST be distinct).
  Drop degenerate triangles, check that every edge is used exactly twice with opposite
  direction, and that the signed volume is positive. Fail the export instead of writing an
  invalid object.
- **Placement** (Core 3.1, 3.3, 3.4.3.1): geometry is baked in the assembly pose, so the
  build `<item>` carries no `transform` and the model can sit anywhere, including negative
  coordinates. Write each object's mesh near its own origin and carry its position in the
  item `transform`; keep the model in the positive octant. Check against Orca whether this
  is what fixes "does not respect the placement".
- **Production extension** (Production 3.1-3.3): the writer uses `p:path` and requires `p`
  but writes no `p:UUID` on `<build>`, `<item>`, `<object>` or `<component>`, all MUST.
  Add them (deterministic UUIDs, so rebuilds are byte-stable).
- **Materials**: a filament slot is currently only a Bambu `extruder` entry. Add a Core
  `<basematerials>` group (one `<base>` per used slot) and `pid`/`pindex` on the mesh
  objects (never on component-containing objects, Core 4 rule), so non-Bambu consumers see
  the slot separation. No colour data exists in the plan, so colours are display-only
  placeholders and no Materials-extension `colorgroup` is emitted.
- **Number format**: write vertex coordinates with a fixed, locale-independent decimal
  format (no exponent), matching `ST_Number`.
- **Validation**: add a conformance check (in tests and in `build.py`'s export path) that
  re-reads the written package and verifies the rules above.

## Capabilities

### New Capabilities
- `3mf-spec-conformance`: the 3MF package, model part, mesh, build and material structure
  the exporter writes conforms to the 3MF Core, Production and Materials specs, and the
  exporter refuses to write a non-conforming object.

### Modified Capabilities
- `multi-color-export`: the grouped-object layout gains Production UUIDs and base-material
  references, and the generator-identification requirement is re-stated as an explicit
  compatibility exception to the metadata rule.

## Impact

- Code: `src/exporters/threemf_multi.py`, `src/exporters/threemf.py`, `src/deliverables.py`
  (placement handed to the writer), `src/mesh_io.py` (orientation / volume check).
- Tests: `tests/test_exporters.py` plus a new package-conformance test.
- Docs: `reference/scripts.md`, `FILES.md` if a helper module is added.
- No change to STL, STEP or any other format; no new dependency (stdlib `zipfile`,
  `xml.etree`, `uuid`, and the already-used numpy / trimesh).
