# Proposal

## Why

Issue #461 ("Port the reference content"): four pieces of guidance from torno are
missing from cq-design, or are not where the builder would read them. The builder
authors parts from `reference/` (injected into the part prompt) and silently loses
geometry in ways no current entry warns about; fit clearances and horizontal-hole
sizing have no table; and the main session has no rule on how far to trust a
measurement or a downloaded model.

## What Changes

- `reference/CadQuery Anti-Patterns.md`: add four silent-failure entries, each with
  bad and good code: (a) a boolean that drops geometry yet stays valid, (b) edges
  selected before an earlier operation belong to the old shape, (c) an unassigned
  result is lost, (d) a disjoint union yields several solids. Point at the existing
  `cq_verify` helpers where one covers the check; inline `assert` otherwise.
- `src/profile.default.json` and `src/printer_profile_schema.json`: no fit table in the
  guide; the profile is the one place for fit numbers. Add the missing ones: a `snug`
  entry in `fit_clearance_mm` and a `horizontal_hole_allowance_mm` value. `prompts/planning.md`
  rule 4 gains `snug`.
- `reference/FDM 3D Print Design Guidelines.md`: a horizontal-hole sizing bullet in
  "Holes & Openings" and a one-line pointer from "Baseline & Tolerances" to the profile's
  `fit_clearance_mm`. No fit table.
- `skill/phase1_requirements.md`: add the tolerance-by-source table (hand-measured,
  datasheet, guess) tied to the `parameters.py` origin tags.
- `skill/phase0_sourcing.md`: one line that a downloaded model is someone's
  drawing, not the real object.
- All text is rewritten, not copied from torno (Apache-2.0), so no attribution is
  needed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reference-injection`: the Anti-Patterns and FDM guide gain content requirements
  (silent-failure entries; horizontal-hole sizing; fit numbers live in the profile).
- `printer-profile-config`: `fit_clearance_mm` gains `snug`; the profile gains a
  horizontal-hole allowance.
- `sourcing-triage`: Phase 0 states that a found model is not the real object.
- `dimension-validation-checkpoint`: Phase 1 states a tolerance margin per
  dimension source.

## Impact

- The two `reference/` files, two `skill/phase*.md` files, `prompts/planning.md` rule 4,
  and the profile schema/default/planning render (additive optional keys, no breaking
  change). Existing `profile.json` files stay valid.
- Cold-context part prompts grow slightly (Anti-Patterns sections are tagged
  `always`; the FDM additions go into existing sections, so no new tag). The
  prompt-token-budget trimming is unaffected.
- Tests: `tests/test_render_prompt.py`, `tests/test_token_budget.py` and any
  skill-doc-structure test must still pass.
