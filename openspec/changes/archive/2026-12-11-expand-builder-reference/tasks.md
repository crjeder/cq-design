# Tasks

## 1. Anti-Patterns silent failures

- [x] 1.1 Grep `src/script_lint.py` finding names for stale edges, unassigned result and solid count; drop any entry already caught mechanically with a hint (per the existing prose-drop requirement). Verify: grep output recorded in the commit message.
- [x] 1.2 Add the `always`-tagged "Silent failures" section to `reference/CadQuery Anti-Patterns.md` with the four entries (bad and good code, check named, cross-ref to Index-selector fragility). Verify: `uv run pytest tests/test_render_prompt.py` passes and a cold render of a no-block part contains the section.
- [x] 1.3 Confirm each good snippet runs: execute the four good examples with `run_cadquery_model.py` and the bad ones show the described symptom. Verify: command output shows `success` and the expected solid count/volume.

## 2. Profile and FDM guide

- [x] 2.1 Add optional `fit_clearance_mm.snug` and `horizontal_hole_allowance_mm` to `src/printer_profile_schema.json` (fix the stale description text) and set 0.12 / 0.15 in `src/profile.default.json`. Verify: `uv run pytest tests/` profile tests pass and a profile without the keys still validates.
- [x] 2.2 Add `horizontal_hole_allowance_mm` to the planning render key list in `src/render_prompt.py` and to `NEVER_WRITTEN` in `src/orca_profile.py`; add `snug` (0.12) to rule 4 in `prompts/planning.md`. Verify: new tests in `tests/test_render_prompt.py` (profile block contains the key) and `tests/test_orca_profile.py` (value survives import) pass.
- [x] 2.3 Add the pointer line to "Baseline & Tolerances" and the horizontal-hole allowance bullet to "Holes & Openings" in `reference/FDM 3D Print Design Guidelines.md` (no fit table; skip allowance when the slicer compensates). Verify: planning render contains the pointer; cold render for `["teardrop_bore"]` contains the bullet.
- [x] 2.4 Update `reference/scripts.md` or profile docs that list `fit_clearance_mm` keys, if any. Verify: grep for `press_fit` in docs shows no stale list.
- [x] 2.5 Run `uv run pytest tests/test_token_budget.py tests/test_render_prompt.py`. Verify: pass.

## 3. Skill docs

- [x] 3.1 Add the tolerance-by-source table to `skill/phase1_requirements.md`, tied to the origin tags. Verify: the skill-doc-structure test (and `uv run pytest tests/`) passes.
- [x] 3.2 Add the one-line found-model caveat to the intro of `skill/phase0_sourcing.md`. Verify: same tests pass; line appears once.
- [x] 3.3 Check `FILES.md`/`ARCHITECTURE.md` for any description of these files that needs a matching edit. Verify: grep shows no stale description.

## 4. Final check

- [x] 4.1 Run `openspec validate expand-builder-reference --strict` and the full `uv run pytest tests/`. Verify: both clean.
