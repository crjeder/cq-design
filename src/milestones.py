"""The pipeline's milestone table: the single source of truth for step order.

Leaf module (stdlib only, imports nothing from `src/`) so that both `pipeline.py` (the state
machine) and `log.py` (which refuses to journal a milestone by hand) can read it without an
import cycle. `pipeline.py` re-exports `MILESTONES`.
"""

# base milestone -> (needs_id, prerequisites, optional)
# Prerequisites are base names; "part_accepted:*" means every plan part.
MILESTONES: dict[str, tuple[bool, list[str], bool]] = {
    "phase0/rung_decision": (False, [], True),
    "phase0/sourcing_skipped": (False, [], True),
    "phase1/topology_confirmed": (False, [], True),
    "phase1/dimensions_approved": (False, [], False),
    "phase2/plan_written": (False, ["phase1/dimensions_approved"], False),
    "phase2/plan_approved": (False, ["phase2/plan_written"], False),
    "phase3/stub_approved": (True, ["phase2/plan_approved"], True),
    "phase3/escalation": (True, ["phase2/plan_approved"], True),
    "phase3/part_accepted": (True, ["phase2/plan_approved"], False),
    "phase3/design_approved": (False, ["phase3/part_accepted:*"], False),
    "phase3/orientation_chosen": (False, ["phase3/design_approved"], False),
    "phase3/assembly_written": (False, ["phase3/orientation_chosen"], False),
    "phase3/gate_result": (False, ["phase3/assembly_written"], False),
    "phase4/delivered": (False, ["phase3/gate_result"], False),
}
