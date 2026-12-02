# Evals, telemetry and failure mining -- details

Tasks: [TODO.md](../TODO.md#2-evals-telemetry-and-failure-mining). Items come from the related-project survey ([related_projects.md](related_projects.md)); each is one openspec change with one runnable test. Item 1 produces the evidence item 2 needs.

### Test cases to add

Salacia case
- [ ] [SUP Silencer](https://makerworld.com/de/models/2871437-paddleboard-sup-deflation-silencer#profileId-3205902)
- [ ] beamer-halter

### Failure-mode mining

`python src/log.py attempt stats <dir>` exists. The 2026-12-01 run (144 logs) found six
types over threshold, but attempt records hold only the type and most failures predate
the step-list contract, so no "Run environment facts" line was added. Re-run on logs
from step-list runs; a fact line needs a cause, which may mean logging error messages.

### Under-specified eval cases (DONE, #351; scores `clarification` only, `assumption` pending item 5)

Source: ProCAD, CadAgent; intent-recognition item 5.

- Why: every case in `evals/cases/` is well specified, so no elicitation or
  assumption change can regress and the scorecard cannot see it. It is the gate on
  items 5 and 6 and on `spec audit` work.
- Do: (a) 4 new cases under `evals/cases/` whose `request.md` omits one named
  category each (missing dimension, conflicting constraint, unstated frame, unstated
  fit/load), plus 2 well-specified controls; `case.json` gets
  `expect: {"ask": true|false, "category": "..."}`. (b) `run_evals.py` scores
  `asked_when_needed` and `asked_when_not` from the run's `request_log`
  `clarification` entries (and `assumption` entries once item 5 lands), reported
  separately so asking about everything cannot win. (c) `tests/test_eval_corpus.py`
  validates the new `expect` block; `tests/test_run_evals.py` scores a fixture run.
- Done when: the scorecard prints both rates and a control case that triggers a
  question lowers `asked_when_not`.
