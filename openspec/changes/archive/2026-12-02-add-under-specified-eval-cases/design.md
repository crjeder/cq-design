## Context

`run_evals.py` scores a run directory against `evals/cases/`: each case has a `request.md`, golden
meshes, a golden `BUILD_PLAN.json`, and `case.json`. The unattended `--generate` prompt currently
says "no user to answer clarifying questions ... proceed without asking", so an agent that wants to
ask leaves no trace. The run's `BUILD_PLAN.json` carries an append-only `request_log` whose
`kind` enum already has `clarification`; no schema change is needed.

## Goals / Non-Goals

**Goals:**
- A scorecard that separates "asked when it should" from "asked when it should not".
- 4 under-specified cases (one omitted category each) and 2 well-specified controls.
- Deterministic scoring in `run_evals.py` with tests that need no model and no CadQuery.

**Non-Goals:**
- Scoring `assumption` entries (assume-vs-ask item 5 has not landed).
- Judging whether the question asked was the right question; only that one was asked.
- Chamfer scoring for under-specified cases (no single correct geometry).
- Changing the `request_log` schema or the planner's elicitation behavior.

## Decisions

**`expect` lives in `case.json`.** `{"ask": bool, "category": str}`. `category` is one of
`missing_dimension`, `conflicting_constraint`, `unstated_frame`, `unstated_fit_load` when
`ask` is true; absent or `null` when false. Optional: cases without `expect` are unaffected and
excluded from both rates. Alternative (separate manifest file) rejected: `case.json` already
holds per-case scoring metadata.

**Unattended prompt change, gated on `expect`.** For a case with `expect`, `generate_case` replaces
"proceed without asking" with: if you would ask the user, append a `clarification` entry whose
`text` is the question (`log.py request add --kind clarification`), then proceed on the most common
reading and record it in `planning_notes`. Cases without `expect` keep today's prompt byte for byte.
Without this, "asked" is unobservable in a headless run. Alternative (scoring planning_notes
prose) rejected: free text, not checkable.

**Scoring.** `asked = any entry with kind == "clarification"` in the run's `BUILD_PLAN.json`
`request_log`. A missing plan or `request_log` counts as not asked. Per case: `asked_when_needed`
is 1.0/0.0 for `expect.ask == true` cases, `asked_when_not` is 1.0/0.0 for `expect.ask == false`
cases, otherwise `None`. Aggregate is the mean over non-`None` values, so the two rates stay
independent. `asked_when_not` is a false-alarm rate (lower is better); name and doc say so.

**Under-specified cases have no golden.** There is no single correct mesh, so they ship
`request.md` and `case.json` only. `score_case` skips chamfer for a case with `expect.ask == true`
and no `BUILD_PLAN.json`, reporting only the ask metric. Controls are normal full cases (golden
plan + mesh) so they also exercise geometry scoring. `test_eval_corpus.py` relaxes
self-containment for `expect.ask == true` cases only. Alternative (author a golden for the
"most common reading") rejected: it would pin one assumption as correct, the thing under test.

**Case size bound.** `test_corpus_has_about_ten_cases` caps at 15; 13 + 6 = 19. Raise the cap to
20 rather than removing it.

## Risks / Trade-offs

- [An agent asks on every case and the metric rewards it] -> controls feed `asked_when_not`, and
  both rates print side by side.
- [Only 2 controls, so `asked_when_not` is 0, 0.5 or 1] -> coarse by design; acceptable as a gate,
  add controls later if it proves noisy.
- [Run records the question as a `clarification` entry although the schema says "verbatim user
  wording"] -> the entry's text in an unattended run is the agent's question; documented in
  `evals/README.md`, scoring reads only `kind`.
- [Existing goldens' `request_log` absent] -> unaffected; only the run's plan is read.
