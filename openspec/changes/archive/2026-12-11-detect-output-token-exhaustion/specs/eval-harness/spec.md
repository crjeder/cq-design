## ADDED Requirements

### Requirement: Generation records an output-token stop

`evals/run_evals.py --generate` SHALL, when a case's result envelope shows the run ended
because it ran out of output tokens, print an error naming the case and the signalling
envelope field and value, and SHALL record an `output_token_limit` entry (field and value)
in that case's `cost.json`. Both generation runners (`run_evals.py` and
`cadgenbench_run.py`) SHALL write the same `cost.json` entry. A case without the signal
SHALL have no such entry.

#### Scenario: Truncated generation is distinguishable
- **WHEN** a case's envelope carries the output-token-limit signal
- **THEN** `<case>/cost.json` has `output_token_limit` with the field and value, and stderr names the case

#### Scenario: Normal generation
- **WHEN** a case's envelope has no such signal
- **THEN** `cost.json` has no `output_token_limit` key
