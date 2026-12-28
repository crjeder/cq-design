# Design

## Context

`run_cadquery_model.main` has the failing run's stderr in `proc.stderr` and translates it with
`_translate_stderr` (answers the issue's open question). Observed with the installed CadQuery:
a too-large fillet and chamfer both raise `OCP.StdFail.StdFail_NotDone: BRep_API: command not
done`, typed `fillet_failure`. A kernel crash yields `native_crash` with no traceback.

`Workplane.fillet`/`chamfer` and `blocks.part._finish` all end in the solid-level `fillet` /
`chamfer` methods on `cadquery.occ_impl.shapes.Mixin3D`. `edge_treatment_check._run_with_hook`
already uses the same patch-and-rerun technique one level up.

## Goals / Non-Goals

**Goals:** findings in `errors[].hint`, using only the script path and environment the wrapper
already has.

**Non-Goals:**
- Fillets that "succeed" but produce an invalid solid (reported as `invalid_brep` today).
- The `cadquery.occ_impl` free functions `fillet()`/`chamfer()`, and 2D wire fillets.
- `finishing_probe_failed` errors: edge sizes there are plan values and go to the user.
- Auto-applying a smaller size.

## Decisions

**Hook the call instead of taking a selector.** The probe patches `Mixin3D.fillet`/`chamfer`,
runs the script with `runpy`, and keeps `(solid, edges, size, exception)` of a failing call. It
diagnoses only if that exception is in the propagating exception's `__cause__`/`__context__`
chain, so a failure the script itself catches is ignored. The issue's `--param`/selector inputs
are dropped: nothing could supply them.

**Own process, CLI.** `fillet_probe.py <script>`, spawned by the wrapper with the same `env` and
temp `cwd`. Allowed by the CLAUDE.md rule: OCC-crash and timeout isolation. Importing it into the
wrapper would let a segfault take the JSON output with it.

**Trigger.** Non-zero exit and an error of type `fillet_failure`, `command_not_done` or
`native_crash`, or `Failed creating a fillet` in stderr. A trigger with no failing fillet/chamfer
call yields no findings and leaves the hint as is, so over-triggering costs only time.

**Streaming report.** The probe prints a cumulative JSON line (`op`, `size`, `edges`,
`failing_alone`, `failing_pairs`, `max_radius`, `complete`) before each call into the kernel on
the failing operation and after each finding. The wrapper takes the last complete line, which
covers segfault and timeout with one path. Before each original `fillet`/`chamfer` call the probe
also prints that call's size and edges, so a crash inside it is still named.

**Trials.** A trial passes when the builder succeeds and the result `isValid()`. Order:
1. each edge alone, at the requested size;
2. bisection for the whole set between 0 and the requested size, to 0.05 mm, reporting the last
   size that passed (chamfer `length2` scales with `length`);
3. pairs of edges that each pass alone, adjacent pairs first (non-adjacent ones can collide
   across a thin wall).

Bisection runs before pairs because it is cheap and the most useful number.

**Budget.** 60 s inside the probe, checked between trials; the wrapper's subprocess timeout is a
little longer. ponytail: fixed budget, no flag until a real part needs one.

## Risks / Trade-offs

- [Pass/fail is not monotonic in size in OCC] -> only report a size that was actually built and
  valid; it may not be the true maximum.
- [A trial segfaults] -> streaming report keeps earlier findings, marked incomplete.
- [O(n^2) pairs on large edge sets] -> pairs run last and stop at the budget.
- [Script is not deterministic or has side effects] -> it runs once more, in the temp dir, only
  after a failure.
