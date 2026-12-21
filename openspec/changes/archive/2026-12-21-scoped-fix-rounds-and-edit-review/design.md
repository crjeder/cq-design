# Design

## Context

The gate only reports. A `fix` finding resumes the part's builder; the gate re-runs with
`--previous` and a `delta` decides keep or `script_history.py restore accepted`. The
builder keeps its context across resumes, so repeats are already partly visible to it.
Visual review runs once per part, before done (auditor, separate vision model).

## Decisions

**History lives in the resume message, assembled by the orchestrator.** Each round appends
`round <n>: <finding types> -> resolved=<..> regressed=<..> reverted=<yes|no>`; the next
resume lists them under "Previous fix attempts that did not resolve these issues" and says
to change only the failing construct. Rationale: prose in `phase3_build.md`, no new script,
history already exists in the saved `round<n>.json` reports. Alternative (read
`attempts.jsonl` via `fold_attempts`) rejected: it records wrapper runs, not gate rounds.

**Re-view is conditional, not per edit.** Probes and gate checks are exact, free and
repeatable; vision is approximate on dimensions and costs image tokens. Re-view only when a
geometry-changing fix could regress something numbers miss. Trigger: the edit touches a
part with a `visual`-kind acceptance statement, or the geometry diff shows a changed region
no probe covers. Builder views the edited feature; auditor re-runs only on a builder-reported
mismatch.

**Measure before widening.** `audit_eval.py` scores the auditor alone on numeric defects a
gate check would also catch. Add a gate-only column and vision-only variants first; if the
auditor adds no catch beyond the gate, drop the re-view requirement.

## Risks

- Trigger "region no probe covers" is judgment; keep it to the `visual`-statement test if
  the diff test proves unreliable.
- Prompt-only history can be dropped by a long resume; acceptable, the revert line remains.
