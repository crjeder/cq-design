# Spec Delta

## ADDED Requirements

### Requirement: Edge treatment sizes are checked before the kernel

Before applying a plan edge treatment, the finishing pass SHALL compare its size with the
adjacent-edge limit that `check_fillet` and `check_chamfer` use, computed over the edges
selected for that edge set. When the size is greater than or equal to the limit, the pass
SHALL raise a typed `finishing_probe_failed` error with action `ask_user` that names the
edge set, the size and the limit, without calling the kernel's fillet or chamfer.

#### Scenario: Fillet larger than the adjacent edges allow

- **WHEN** a `box` instance 20 x 10 x 5 mm declares `edges: {"vertical": 6.0}` and the
  accepted pose leaves the vertical edges vertical
- **THEN** the finishing pass reports `finishing_probe_failed` naming `plate.vertical`,
  the 6.00 mm size and a 5.00 mm limit, and the body is left untreated

#### Scenario: Size within the limit is applied unchanged

- **WHEN** a `box` instance 20 x 10 x 5 mm declares `edges: {"vertical": 1.0}` in the same
  pose
- **THEN** the vertical edges are filleted 1.0 mm as before
