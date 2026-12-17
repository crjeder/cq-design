# Design

## Context

Docs-only change; motivation in `proposal.md`. Observed state before drafting:

- `reference/CadQuery Anti-Patterns.md` (8.2 KB) has no silent-failure section. Related
  code exists: `src/cq_verify.py` has `verify_boolean` (no-op boolean), `verify_stage`
  (`vol_min`/`bbox`) and `verify_feature_bounds`; `script_lint.py` showed no matching
  check for stale edges, unassigned results or disjoint unions (a grep of its finding
  names, to be re-confirmed in task 1.1).
- The FDM guide has no fit table. "Baseline & Tolerances" only says a clearance fit needs
  >= 0.2 mm gap. The profile default `fit_clearance_mm` is press 0.0, snap 0.15,
  sliding 0.25, loose 0.5, and `prompts/planning.md` rule 4 resolves `clearance_mm`
  from the user, then the profile, then those defaults.
- "Holes & Openings" already covers horizontal-hole *shape* (teardrop peak, flat roof
  0.4 mm above the circle) but not *size* compensation. That section is tagged for
  `port_cutout, cable_slot, teardrop_bore`, so it only reaches parts using those blocks.
- Phase 1 already ties `parameters.py` constants to origin tags (`# user`,
  `# researched`, `# assumed`) and has an "assume at parameter level" rule.

## Goals / Non-Goals

**Goals:** the four additions, each rewritten in this repo's voice, each landing where
the reader of that phase will see it.

**Non-Goals:** no new `src/` helper (no `verify_solid_count`), no new lint rule, no change
to the existing `fit_clearance_mm` defaults, no automatic tolerance arithmetic. A
deterministic margin or solid-count check would belong in a script per `CLAUDE.md`
"Program vs. prompt"; that is a separate change if wanted.

## Decisions

1. **Anti-Patterns: one new `always`-tagged section "Silent failures (valid but wrong)"
   under Tier 1**, four short entries. Alternative: scatter across tiers. Rejected: the
   four share one symptom (wrapper reports success), so one heading is findable.
   Entry (b) cross-references the existing "Index-selector fragility" instead of
   repeating it; entry (a) points at `verify_boolean`/`verify_stage` rather than raw
   asserts; (d) uses `assert len(result.solids().vals()) == 1`.
2. **No fit table in the guide; the profile is the single source** (user decision).
   Missing numbers go into `profile.default.json`: `fit_clearance_mm.snug` = 0.12 (middle
   of the issue's 0.10-0.15) and `horizontal_hole_allowance_mm` = 0.15 (middle of
   0.1-0.2). Existing press 0.0 / snap 0.15 / sliding 0.25 / loose 0.5 are kept: sliding
   and loose already sit inside the issue's ranges; press 0.0 is kept because changing it
   would shift every press-fit plan. "Baseline & Tolerances" gets one pointer line.
   `prompts/planning.md` rule 4 lists `snug` with fallback 0.12. Both new keys are
   optional, so existing profiles validate. `horizontal_hole_allowance_mm` joins
   `NEVER_WRITTEN` in `orca_profile.py` (Orca's `xy_hole_compensation` is a different,
   slicer-side value) and the planning render's key list. Alternative: a table in the
   guide. Rejected: duplicates the profile and drifts.
3. **Horizontal-hole size bullet goes into "Holes & Openings"**, worded as a diameter
   allowance for the printed bore, separate from the roof-shape rule. Tag left as is:
   hand-rolled horizontal holes are already steered to `teardrop_bore` by lint, which
   brings the section in.
4. **Tolerance table goes in `phase1_requirements.md`** after "Ask vs. assume", mapped
   to the origin tags (hand-measured -> `# user`, datasheet -> `# researched`, guess ->
   `# assumed`). Phase 1 is where the source of each value is known; Phase 4 is too late
   to affect the plan. Guidance only: the margin informs the reformulation and the
   "adjust after a test fit" note, it is not added to constants automatically.
5. **Phase 0 line goes once, in the intro**, not per rung, so it covers rungs 1-4.
6. **Rewrite, not copy.** Torno is read for the idea only; no verbatim text, so no
   commit attribution is required. Examples use this repo's idioms (`from blocks import`,
   `result`).

## Risks / Trade-offs

- [Always-tagged text grows every cold part prompt] -> keep the new section under about
  1.5 KB; `tests/test_token_budget.py` and `tests/test_render_prompt.py` must pass.
- [Allowance stacks with the slicer's `xy_hole_compensation`] -> the guide bullet says
  to skip the allowance when the slicer already compensates.
- [The builder prompt does not receive the profile] -> the guide bullet states the default
  value and names the key; the planner sees the profile value.
- [The snug and hole-allowance numbers originate in torno and no file in `reference/` backs
  them; the issue's acceptance wants a source] -> cite Rahix (already the guide's source)
  only if it actually states them, else label the ranges "typical, tune by test print".
  Do not invent a citation.
- [Section names are cited elsewhere] -> new sections only; no rename, so cited names
  stay resolvable.

## Open Questions

- Whether the 0.1-0.2 mm horizontal-hole allowance stacks with the 0.4 mm flat-roof
  offset for large bores. Default in the draft: it is a diameter allowance for the
  circular portion; the roof offset is a separate shape rule. Confirm on a test print.
- Whether the tolerance margin should later be enforced by a script (see Non-Goals).
