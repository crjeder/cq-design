## 1. Fix-round history

- [x] 1.1 In `skill/phase3_build.md` fix loop, add the previous-attempts block (finding types, delta outcome, reverted/kept) and the "change only the failing construct" instruction to the resume message
- [x] 1.2 Record each round's summary from the saved `round<n>.json` reports; no new script

## 2. Conditional re-view

- [x] 2.1 In `skill/phase3_build.md`, after a kept geometry-changing `fix` round, add the re-view step and its trigger for re-running the auditor
- [x] 2.2 In `prompts/builder.md`, add the instruction to view the edited feature with `--feature` / `--detail` and report `visual_mismatch`

## 3. Measure gate vs auditor

- [x] 3.1 Extend `evals/audit_eval.py`: run `quality_gate` per variant and record gate detection next to the auditor verdict
- [x] 3.2 Add vision-only variants (mirrored cutout, hole on wrong face) with expected `fail`
- [x] 3.3 Run `--run` once. Result 2026-12-21 (claude-sonnet-5-5, 5 defects): gate 1, auditor 5, auditor-only 4 (short_upright, missing_hole, mirrored_notch, cbore_wrong_face), $0.97 for 6 runs, ~$0.19 per catch. Caveats: thin plan (no position_mm or acceptance statements), auditor also sees PARAMETERS, one run each. Section 2 stays

## 4. Wrap up

- [x] 4.1 Update `evals/README.md` for the new columns and variants
- [x] 4.2 Rewrite GitHub issues #327 and #365 to the narrowed scope and link this change
