# Proposal

## Why

A hallucinated method or keyword (`AttributeError`, `TypeError: unexpected keyword argument`) is reported as `occ_exception` with a hint about coincident faces and boolean order, which sends the builder after the wrong cause ([issue #514](https://github.com/crjeder/cq-design/issues/514)). The true answer (the real signature or the nearest real name) is available in the failing process.

## What Changes

- New error type `api_error` for `AttributeError`, `TypeError`, `NameError` and `ImportError` raised by a model script, in place of `occ_exception`.
- For names in `cadquery` and `blocks`, the hint states the truth: the real signature for a bad call, close matches for a missing attribute or import.
- The entry carries the script line number.
- OCC kernel exceptions, `cq-verify` markers and `native_crash` are classified as before. The `errors` shape (`type`, `message`, `hint`) is kept.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `structured-errors`: adds classification and hints for Python API errors (added requirements only).

## Impact

- `src/run_model_shim.py`: classifies the live exception and reports it on the existing `@@cq-shim@@` channel.
- `src/run_cadquery_model.py`: uses that record instead of parsing stderr.
- `reference/scripts.md`, `tests/test_run_wrapper.py`.
- No new dependencies. No change to `quality_gate.py`: every error of a failed run is already blocking.
- Behavior change for consumers of error types: these four exception classes no longer count under `occ_exception` in telemetry.
