# Design

## Context

`interfaces[].type` is a free string. `joints[].members[]` references parts and block `emits` ids, not interfaces. Advisory checks in `src/plan.py` return `list[str]` and are printed by `_cmd_validate`.

## Goals / Non-Goals

**Goals:** one `check_interface_pairs(plan) -> list[str]` next to `check_shared_interfaces`.

**Non-Goals:** schema changes, an endpoint-pair record (Amagine style), comparing clearance values or geometry, promoting to error.

## Decisions

- **Pair by type, not by name.** A shared name on unlinked parts already triggers the shared-interface finding, so requiring it would contradict that check.
- **A fixed complement dict in `plan.py`.** Alternative: derive from the inventory, but it has no dock-type field and only two blocks carry `emits`.
- **Joint exemption is per part.** Joint members cannot be matched to interfaces.
- **Skip single-part plans.** `evals/cases/cat-step` declares a `socket` for a wooden pole; there is no part to pair with. Alternative: exempt interfaces with `connector`, but `silica-tray` uses `connector` on internal mates.
- **Clearance on either side is enough.** The allowance is normally modelled on one half.

## Risks / Trade-offs

- A part in a joint can hide an unrelated unpaired dock on it -> accepted while advisory.
- `face_mount` against a wall in a multi-part plan warns -> message says to ignore it for an external mate.
- A print-in-place pair held by two unions of one part warns -> those use `joint_axis`-style types or `joints`.
- A free-string type spelled differently (`snap-hook`, `dovetail_corner`) is not checked.
