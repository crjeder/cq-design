# Tasks

## 1. Establish the real signal

- [x] 1.1 Run a throwaway `claude -p --output-format json` that is forced to exceed its output limit (document the knob used); save the envelope under `tests/fixtures/` and note which fields mark the stop. Verify: fixture file exists and the note names the field(s).

## 2. Detector

- [x] 2.1 Add `src/claude_envelope.py::output_token_error(env)` matching the signal(s) from 1.1, returning `{"field", "value"}` or `None`. Verify: `uv run pytest tests/test_claude_envelope.py` covers the 1.1 fixture, a usage-limit envelope, an ordinary `is_error` envelope and a clean envelope.

## 3. Runners

- [x] 3.1 `evals/cadgenbench_run.py`: after envelope parse, on a hit print the fixture, cause and source to stderr, add `output_token_limit` to `cost.json`, return False. Verify: `uv run pytest tests/test_cadgenbench_run.py` with a faked subprocess envelope asserts stderr text, `cost.json` key and that the next fixture still runs.
- [x] 3.2 `evals/run_evals.py::generate_case`: same print and `cost.json` key. Verify: test with a faked `subprocess.run` envelope.

## 4. Docs

- [x] 4.1 Document the `output_token_limit` `cost.json` key in `evals/README.md` and the helper in `reference/scripts.md` + `FILES.md`. Verify: grep finds the key in both docs and the helper in FILES.md.
