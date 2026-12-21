# Proposal

## Why

Issues #327 and #365 were written against an older design. #327 targets a gate-side
`claude -p` rewrite loop that commit 368d5f2 removed; fixes now run as a builder resume
routed by each finding's `action`. #365 asks for a mandatory visual review after every
geometry change, which would re-check at image-token cost what probes and gate checks
already verify exactly. Two small gaps remain: a later fix round does not know what earlier
rounds tried, and a geometry-changing fix can pass the gate yet regress something only a
picture shows.

## What Changes

- Fix-round resumes carry the history of earlier rounds for the part: each round's finding
  types and the `delta` outcome, not only a one-line "previous edit reverted".
- After a `fix` round that changed geometry, re-view only the edited feature (builder
  `--feature` / `--detail` views); re-run the auditor only when the edit touches a
  `visual`-kind acceptance statement or changes a region no probe covers.
- Extend `evals/audit_eval.py` to run `quality_gate` on each seeded variant and add two
  variants only vision should catch (mirrored cutout, hole on the wrong face), so the
  gate-vs-auditor split and cost per catch are measured.
- Rewrite #327 and #365 to this narrowed scope. No changed-lines cap: the script cannot be
  rewritten wholesale any more.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality-gate-fix-policy`: fix-round resumes include prior rounds' history.
- `visual-self-review`: conditional re-view after a geometry-changing fix round.

## Impact

- `skill/phase3_build.md` (fix loop), `prompts/builder.md` (re-view step).
- `evals/audit_eval.py`, `evals/README.md`, `FILES.md` unchanged unless a file is added.
- No change to the `run_cadquery_model.py` JSON contract or gate report schema, unless
  history is read back from `attempts.jsonl` (decided in design).
