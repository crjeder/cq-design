# Design

## Context

`quality_gate._analyze_stl` already fails a posed part that exceeds `build_volume_mm`
(see `build-volume-check` spec), using the mesh. That check runs after the part script is
built. At plan time the planner has only `parts[].dimensions` (`w_mm`, `d_mm`, `h_mm`), so a
fit test there is a box-versus-box comparison. The planner already splits a model into parts
joined by joints (planning rules 6 and 7), so sectioning needs no new schema object.

See proposal.md for motivation.

## Goals / Non-Goals

**Goals:**
- Oversize parts are detected and split during planning, before any part script is written.
- The fit test is deterministic and lives in `src/plan.py` validation.

**Non-Goals:**
- No automatic cutting of geometry. The planner chooses cut planes; the builder authors each
  section.
- No rotation-aware fit at plan time. The posed-mesh gate remains the authority for yaw.
- No change to the print-orientation optimizer or the gate.

## Decisions

- **Box fit over axis-aligned orders.** Compare each of the six axis-aligned
  permutations of `(w, d, h)` against `(x, y, z)`. Alternative: yaw-aware fit as in `mesh_io.build_volume_metrics`. Rejected:
  a plan has no mesh, and the planner should not rely on a diagonal fit it cannot draw.
  Ceiling: a part that fits only diagonally is split unnecessarily. Upgrade path: none
  needed unless a real part hits it.
- **Check in `plan.py validate`, not in the prompt.** A prompt rule cannot enforce the fit;
  the validator can. Per CLAUDE.md, deterministic checks belong in `src/` with a test.
- **Read `profile.json` beside the plan**, matching the gate's convention (`build_volume_mm`
  from the profile beside the plan). Alternative: pass the volume as a CLI argument. Rejected:
  the validator already runs in the plan directory and the gate uses the same file.
- **Sections are ordinary parts with joints.** Alternative: a `sections` object in the
  schema. Rejected: it duplicates `parts[]` and `joints` and would need its own validator and
  summary. Cut faces use the existing joint blocks, so clearance follows rule 4.
- **Planner rule, numbered as a new rule in `prompts/planning.md`.** The planner decides
  where to cut; the rule tells it to cut oversize parts and record cut planes in
  `planning_notes` under category (c), assembly procedure.

## Risks / Trade-offs

- [Planner splits a part that would have fit by yaw] -> accepted; the split is still valid
  and printable, only more joints.
- [Planner cuts without matching joints on both sections] -> `plan.py validate` already
  flags unmatched joints (`_check_joints`); section joints are checked the same way.
- [A section still exceeds the volume after a split] -> the fit check rejects it on the
  next validate run; the planner retries under its 3-attempt limit.
- [Profile missing at plan time] -> the check is skipped (spec scenario); the gate still
  reports oversize after the build.

## Migration Plan

None. Plans without an oversize part validate unchanged. No schema or profile change.

## Open Questions

None.
