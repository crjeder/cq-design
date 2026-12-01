## 1. native_crash error

- [x] 1.1 In `src/run_cadquery_model.py`, append `native_crash` when return code != 0 and `errors` is empty after `_translate_stderr`
- [x] 1.2 Extend the `probe_failed` hint with edge-only contact and the 0.1 mm overlap
- [x] 1.3 Add tests: empty-stderr non-zero exit gives `native_crash`; known OCC exception does not; hint text check
- [x] 1.4 Add `native_crash` to the typed error list in `reference/scripts.md`

## 2. Runner work-dir guard

- [x] 2.1 In `evals/cadgenbench_run.py`, exit with a message when `--run-dir` resolves under `.claude`
- [x] 2.2 Add a test for both scenarios and note the rule in `evals/README.md`
