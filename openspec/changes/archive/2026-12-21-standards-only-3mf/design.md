# Design

## Context

`src/exporters/threemf_multi.py` has one shared body, `_write_model(..., bambu: bool, ...)`, used by
`write_named_3mf` (bambu=True) and `write_single_3mf` (bambu=False). The `bambu` flag gates only the
`Application` metadata and the `Metadata/model_settings.config` zip entry. Objects with several bodies
or a filament use a component layout whose sole reason was to give `model_settings.config` a `<part>`
per body. `write_single_3mf` already produces the standards-only shape, so the target is known to
validate. See proposal.md for why the vendor hints are removed.

## Goals / Non-Goals

**Goals:**
- `write_named_3mf` output has no slicer-specific part or tag and passes `validate_3mf`.
- Delete the code that existed only for the vendor config rather than leaving it disabled.

**Non-Goals:**
- No opt-in vendor mode (decided with the user: drop both plates and extruders).
- No change to STL plate fusion, plan `plate`/`object`/`filament` fields, or mesh welding.
- No attempt to make OrcaSlicer place objects on separate plates.

## Decisions

- **Remove the `bambu` flag and everything behind it** (`_GENERATOR_APPLICATION`, `_model_settings_config`, `object_parts`, `extra_files`), rather than keep a default-off switch. Alternative: opt-in flag. Rejected: it keeps untested dead paths and the plate hint never worked in Orca.
- **Drop `plate` from the `write_named_3mf` object tuple** (`(name, bodies)`), since nothing consumes it. `deliverables.py` stops passing `plate_by_uid`. Alternative: keep the field ignored. Rejected: a parameter that silently does nothing misleads callers.
- **Keep the Production component layout for grouped objects only.** Multi-body objects need components in any case (one object, several meshes with separate materials). An ungrouped union with a filament becomes an inline mesh with `pid`/`pindex`, which Core and Materials permit. This removes the one-member component wrapper.
- **`Application` is omitted** (optional in Core), rather than set to the exporter's own name, so no slicer ever pattern-matches it. `validate_3mf` gains a check that no `BambuStudio-`/`OrcaSlicer-`/`Snapmaker_Orca-` prefix appears and that no `Metadata/` entry exists.
- **Color groups, not base materials.** One `m:colorgroup` per used slot with a single `m:color`, ids following the object ids; `pindex` 0. Alternative: keep `basematerials`. Rejected: OrcaSlicer ignores it, so every object came out as extruder 1.

## Risks / Trade-offs

- [Users lose preassigned plates and extruder slots] -> Documented in `skill/phase4_deliver.md`; the STL `plate_<n>.stl` outputs and `estampo.toml` remain for plate-aware workflows.
- [Orca assigns extruders by colour order, not slot number, and per object only] -> The skill tells the user to check the filament-to-colour mapping in the slicer; per-body colours inside a grouped object are not carried.
- [Existing tests assert the vendor config] -> Rewritten as assertions that it is absent.

## Migration Plan

Behavior change takes effect on the next `/cq-design:build`; previously built `model.3mf` files are unaffected. Rollback is reverting the commit.

## Open Questions

None. Resolved: OrcaSlicer (`bbs_3mf.cpp`, read on `main`) ignores `basematerials` and `pindex`; it reads `m:colorgroup`/`m:color` (one colour kept per group), maps distinct colours to extruders 1..n in group-id order, and takes the extruder from each root object's `pid`. Hence one single-colour group per slot.
