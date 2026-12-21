# Tasks

## 1. Writer

- [x] 1.1 In `src/exporters/threemf_multi.py`, delete `_GENERATOR_APPLICATION`, `_model_settings_config`, the `bambu` parameter, the `Application` metadata line, and the `extra_files` zip entry; drop `object_parts`. Verify: `uv run pytest tests/test_3mf_conformance.py` passes and a built file has no `Metadata/` entry.
- [x] 1.2 Write ungrouped unions (with or without `filament`) as inline mesh objects with `pid`/`pindex`; keep components only for `object` groups; fix the `ids_used`/`group_id` counting. Verify: a test with an ungrouped `filament: 3` union shows an inline object whose `pid`/`pindex` resolve in `validate_3mf`.
- [x] 1.3 Change `write_named_3mf` to take `(name, bodies)` tuples and update its docstring; update the call in `src/deliverables.py` (stop passing `plate_by_uid`). Verify: `uv run pytest tests/test_assembly_and_deliverables.py` passes.
- [x] 1.4 Add to `validate_3mf` a rule that no `Metadata/` entry exists and no `Application` value starts with a slicer prefix (new rule slug, e.g. `slicer-specific`). Verify: a unit test that injects `Application = BambuStudio-2.0` into a package gets that rule.

## 1b. Color groups

- [x] 1.5 Replace `basematerials`/`pindex` with one single-colour `m:colorgroup` per slot (`pid`, `pindex` 0); validate group references. Verify: `tests/test_3mf_conformance.py::test_four_10mm_cubes_with_different_colors` passes.

## 2. Tests

- [x] 2.1 Rewrite the 3MF assertions in `tests/test_assembly_and_deliverables.py` (`_read_model_settings_plates`, `test_model_settings_config_assigns_distinct_plates`) and `tests/test_exporters.py` (`test_writer_multi_body_object_uses_bambu_layout`, the `BambuStudio-` and extruder checks) to assert the vendor config and tag are absent and base materials are present. Verify: `uv run pytest tests/` is green.

## 3. Docs and gates

- [x] 3.1 Update `reference/scripts.md` (`deliverables.py` entry: remove "plate grouping lives in `Metadata/model_settings.config`", the slicer-extruder sentence, add the new rule slug) and `skill/phase4_deliver.md` (the "`model.3mf` preassigns those slots" line becomes: assign filaments and plates in the slicer). Verify: `grep -rn "model_settings\|BambuStudio" reference skill src tests` returns nothing outside archived changes.
- [x] 3.2 Run `uv run ruff check src tests evals && uv run ruff format --check src tests evals && uv run vulture && uv run pylint src && uv run python src/gen_symbols.py`. Verify: all exit 0 and `SYMBOLS.md` has no removed symbols.
- [x] 3.3 Open a freshly built `model.3mf` in OrcaSlicer and record the result in design.md's open question: no "older version" dialog, and whether filament slots map. Verify: the observation is written down.

## Workflow follow-up

- After merge, archive this change so the deltas sync into `3mf-spec-conformance` and `multi-color-export`.
