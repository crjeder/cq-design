# Design

## Context

`plan._check_build_volume` and `quality_gate._printability_issues` skip when the profile has
no `build_volume_mm`. `oracle._extent_errors` compares one part with a statement and
`part_count` compares `len(parts)`, so both contradict planning rule 19's sections.
`write_assembly.py` already writes every union in assembled pose to `stl/`.

## Goals / Non-Goals

**Goals:** the existing volume checks run on a fresh project; overall size and part count
hold for a split object.

**Non-Goals:** sectioned `feature`, `fit` or `spacing` (features split across sections);
migration of existing profiles.

## Decisions

- **Explicit `sections` on the binding.** Alternative: measure the whole model with
  `part: "*"`; rejected, a lid or other separate piece would be counted. Alternative: a
  part-level or plan-level object field; rejected by `print-volume-sectioning`.
- **One field serves size and count.** `part_count` subtracts every listed section, so a
  `sections` list on the extent binding is enough; a `part_count` binding is only needed
  when no extent statement covers the object.
- **Measure STLs in the gate's oracle stage**, reusing `units.stl_path` and
  `units.part_union_ids`; sacrificial unions are excluded. Assembly-pose meshes are the
  whole-model checks' existing input, and stale ones are already reported there.
- **Plan validation checks ids only for a sectioned extent.** An assembled size cannot be
  derived from `dimensions` without poses. An unsectioned "below minimum" error gains a hint
  to list `sections` if the object is split.

## Risks / Trade-offs

- [The planner lists unrelated parts to satisfy a count] → the plan summary shows the
  sections at the user's plan checkpoint.
- [Sections left unposed overlap and measure short or small] → `min_mm` fails, and
  `assembly_interference` reports the overlap.
- [A user with another printer inherits 270 mm] → the profile already names the U1, and
  `sync-profile` overwrites the volume from the Orca presets.
