# Design

## Context

`src/cq_verify.py` holds pre-kernel helpers (`check_fillet`, `check_chamfer`, `check_ligament`, and now `check_cut_depth`, `check_hole_on_face`) that raise marked `RuntimeError`s, which `run_cadquery_model.py` maps through `_VERIFY_HINTS` to typed `errors`. See proposal.md - Why for why builders cannot call them.

Prerequisite check against the code:

- `prompts/part.md` mandates the step form (`Part.select/resize/place`, "nothing from `cadquery`"); `script_lint` rejects `Workplane` calls (`step-script` spec). A part script has no CadQuery body to pass to a `check_*` helper.
- `prompts/part.md` has no `cq_verify` guidance and no "Construction-time verification" section, on this branch or on `main`.
- In the step pipeline, a computed size reaches the kernel in `Part._finish`: `body.fillet(size, edges)` / `body.chamfer(size, None, edges)` inside `try/except Exception`, reported as `finishing_probe_failed` with the OCC message.
- `Part.place` already rejects a cut that removes no volume, and a through-cut is legitimate, so "cut deeper than the body" and a disjoint cut tool need no step-form check.

## Goals / Non-Goals

**Goals:**
- Name an oversize edge treatment before the kernel call, in the pipeline that actually runs.
- Reuse the adjacent-edge rule of `check_fillet` / `check_chamfer`; no second copy of it.

**Non-Goals:**
- Prompt guidance for the `check_*` helpers (no target section; step form forbids the calls).
- A `place(op="cut")` pre-check.
- Cross-kernel checks; changes to `script_lint.py`.

## Decisions

- **Keep `check_cut_depth` / `check_hole_on_face` as raw-script helpers.** They are implemented and tested, and serve raw-CadQuery flows (inline edit and benchmark scripts). Alternative: delete them as unused by the step form - rejected for now to avoid discarding passing, tested work; revisit if no flow adopts them.
- **Expose the adjacent-edge limit over an explicit edge list.** `_size_limit(body, selector)` selects edges from a Workplane; `_finish` already holds the selected edges as a list, so the shared core takes `(all_edges, selected_edges)` and `_size_limit` calls it. Alternative: re-select by string selector in `_finish` - impossible, the edges are chosen by placed curves.
- **Fail with the existing `finishing_probe_failed` type.** The spec already routes it to `ask_user` since edge sizes are plan values. Alternative: a new `fillet_radius` error - rejected, the fix is a plan change, not a script edit.

## Risks / Trade-offs

- [The conservative adjacent-edge rule rejects a size OCC would accept] → same rule as the existing helpers; a test pins both the rejected and accepted cases, and the message states the limit so the plan can be adjusted.
- [Bounds test in `check_hole_on_face` is approximate on non-rectangular faces] → documented limitation; rectangular faces only.
- [Main spec requirement "Generated-script guidance covers the pre-kernel predicates" describes the missing prompt section] → left untouched by this change; flagged as separate spec drift.

## Migration Plan

Additive. A plan whose edge treatment now trips the check was already failing in OCC or about to.
