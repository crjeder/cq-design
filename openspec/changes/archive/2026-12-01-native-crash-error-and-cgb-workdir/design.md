## Context

`_translate_stderr` maps known OCC exception names to typed errors. A segfault or abort
produces empty or non-Python stderr, so nothing matches and `errors` stays empty while
`success` is false.

## Goals / Non-Goals

**Goals:** a typed error for any failed run that no other translation explained; a sharper
hint for edge-only contact; a fail-fast guard for the benchmark work path.

**Non-Goals:** preventing the crash, retry logic, any CLAUDE.md or skill prompt rules, and
fixing the planner or builder behavior.

## Decisions

- Add `native_crash` as a fallback after `_translate_stderr`: if the return code is non-zero
  and `errors` is still empty, append it with the return code in `message`. This is simpler
  than parsing signals per platform (Windows access violation codes differ from POSIX
  negative codes) and also covers unexplained failures.
- Extend the existing `probe_failed` hint text rather than add an error type; the solid-count
  probe already raises it.
- The runner guard checks `".claude" in run_dir.resolve().parts` and exits with a message.
  A harness check is deterministic; a prompt rule is not.

## Risks / Trade-offs

- The fallback label may cover non-crash failures (e.g. `sys.exit(1)` in a script) -> the
  message states "no traceback or known exception" so it is not claimed as a crash.
