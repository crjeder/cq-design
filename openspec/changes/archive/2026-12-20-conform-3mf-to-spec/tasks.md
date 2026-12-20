# Tasks

## 1. Reproduce and pin down the slicer behaviour

- [ ] 1.1 Build a two-plate sample, open it in OrcaSlicer and Snapmaker Orca, record the older-version message condition and the object placement; verified by a short note in the PR with screenshots and the matching `bbs_3mf.cpp` lines.
- [x] 1.2 Add a failing conformance test that builds the sample and asserts each rule in `specs/3mf-spec-conformance`; verified by `uv run pytest tests/test_3mf_conformance.py` failing on the current writer for content type, `p:UUID`, `plate` metadata and item transform.

## 2. Package and metadata

- [x] 2.1 Declare the content type for `Metadata/model_settings.config` in `[Content_Types].xml`; verified by the content-type test passing.
- [x] 2.2 Remove the unprefixed `plate` metadata, add `Title` and `CreationDate`, and list the slicer tags as the single documented exception in code comments; verified by the metadata test.
- [ ] 2.3 Apply the version-tag change decided in 1.1 (if any); verified by opening the sample in Orca without the older-version message.

## 3. Mesh validity

- [x] 3.1 Drop collapsed triangles after `_weld`, then check directed-edge pairing and positive signed volume, raising a typed error per rule; verified by unit tests with a hand-built inside-out cube and a degenerate triangle.
- [x] 3.2 Surface the error through `deliverables.py` / `build.py` in the existing error list; verified by a build test whose body is forced inside-out.

## 4. Placement, production IDs, materials, numbers

- [x] 4.1 Write local-frame meshes with the item `transform` and component transforms; verified by the vertex-equivalence and positive-octant tests.
- [x] 4.2 Add deterministic `p:UUID` on build, item, object and component, and an empty `<build>` in sub-models; verified by the all-identifiers and byte-stability tests.
- [x] 4.3 Emit `<basematerials>` plus `pid`/`pindex` on mesh objects that declare a filament, never on component objects; verified by the slot-reference and no-materials tests.
- [x] 4.4 Format numbers as plain decimals; verified by the tiny-value test.

## 5. Validation and docs

- [x] 5.1 Add `validate_3mf(path)` reading the zip back and returning typed errors, and call it after writing; verified by a test that corrupts a written package and expects the named error.
- [x] 5.2 Update `reference/scripts.md` (exporter contract and new error types) and run `uv run python src/gen_symbols.py`; verified by `git diff` showing the docs and SYMBOLS.md updated.
- [x] 5.3 Run the quality gates: `uv run ruff check src tests evals && uv run ruff format --check src tests evals`, `uv run vulture`, `uv run pytest tests/test_exporters.py tests/test_3mf_conformance.py tests/test_estampo_export.py`; verified by all passing.
