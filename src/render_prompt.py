#!/usr/bin/env python3
"""Render the builder, auditor, planner, or research agent prompt.

Usage:
    python render_prompt.py builder --plan BUILD_PLAN.json --part lid \
        [--override autonomous|staged] [--attempts build/attempts.jsonl] [--out PATH]
    python render_prompt.py audit --plan BUILD_PLAN.json --part lid \
        --script build/lid.py --previews preview/lid_preview.png ... [--out PATH]
    python render_prompt.py planning --request-file build/request.md \
        [--plan BUILD_PLAN.json] [--profile profile.json] [--out PATH]
    python render_prompt.py research --targets-file build/lookup_targets.md \
        [--known-file build/known_context.md] [--out PATH]
    python render_prompt.py sourcing --request-file build/request.md [--out PATH]

Writes the prompt to --out (default build/<part>_prompt.txt / build/<part>_audit_prompt.txt /
build/planning_prompt.txt / build/research_prompt.txt / build/sourcing_prompt.txt) and
prints {"out", "chars", ...} as JSON. Exit 1 on an unknown part or unfilled placeholder.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import Counter
from pathlib import Path

import oracle
from log import (
    _read_records,
    fold_attempts,
    part_author_model,
    plan_revision,
    role_model,
    search_request_log,
)
from pipeline import part_scope
from plan import _is_load_bearing, is_step_script
from printer_profile_validate import validate_profile
from token_budget import effective_cap, estimate_tokens, fit, load_budget, shed_for_attempt

SKILL_DIR = Path(__file__).resolve().parent.parent
REF = SKILL_DIR / "reference"
WALL_AXIS = {
    "north": "y", "south": "y", "east": "x", "west": "x",
    "top": "z", "bottom": "z", "up": "z", "down": "z",
}  # fmt: skip
TEXT_RE = re.compile(r"text|engrave|emboss|label", re.IGNORECASE)
ADV3D_RE = re.compile(r"revolve|loft|sweep|twist", re.IGNORECASE)
LOAD_SECTIONS = {"Snap-Fit Strain Formula", "Rib / Boss / Gusset Ratios"}
MIN_INTENT_CHARS = 120
SHED_POINTERS = {
    "FDM_GUIDELINES": "reference/FDM 3D Print Design Guidelines.md",
    "ENGINEERING_RULES": "reference/Engineering Design Rules.md",
    "CQ_REFERENCE": "reference/CadQuery Pattern Reference.md (and Anti-Patterns)",
}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def block_name(block: str | dict) -> str:
    return block if isinstance(block, str) else block["name"]


def union_ids(part: dict) -> set[str]:
    return {u["id"] for u in part.get("unions") or []} or {part["id"]}


def tagged_sections(
    md: str,
    blocks: set[str],
    extra_titles: frozenset[str] | set[str] = frozenset(),
    scope: str = "always",
) -> str:
    """`## ` sections whose applies_to tag is `scope`, names a block, or whose title is extra."""
    kept = []
    for chunk in re.split(r"(?m)^(?=## )", md)[1:]:
        title = chunk.splitlines()[0][3:].strip()
        tag = re.search(r"<!--\s*applies_to:\s*(.*?)\s*-->", chunk)
        tags = {t.strip() for t in tag.group(1).split(",")} if tag else set()
        if scope in tags or tags & blocks or title in extra_titles:
            kept.append(chunk.rstrip())
    return "\n\n".join(kept) or "(none)"


def scoped_request(plan: dict, part: dict) -> str | None:
    """Approved intent (or the initial entry) plus request_log entries scoped to this part."""
    log = plan.get("request_log") or []
    intent = plan.get("intent") or ""
    if len(intent) < MIN_INTENT_CHARS:
        intent = next((e["text"] for e in log if e.get("kind") == "initial"), "")
    if not intent and not log:
        return None
    pid = part["id"]
    names = [i["name"] for i in part.get("interfaces") or [] if i.get("name")]
    queried = {id(e) for q in [pid, *names] for e in search_request_log(plan, query=q)}
    scoped = [
        e
        for e in log
        if e.get("kind") != "initial"
        and (
            any(t == pid or t.startswith(pid + ".") for t in e.get("targets") or [])
            or (not e.get("targets") and id(e) in queried)
        )
    ]
    lines = [f"Intent: {intent}"] if intent else []
    lines += [f"- [{e['kind']}] {e['text']}" for e in scoped]
    return "\n".join(lines)


def _mentions(entry: dict, pid: str, name: str) -> bool:
    """Whether a request_log entry targets the interface `name`, or (untargeted) names it."""
    if entry.get("targets"):
        return name in entry["targets"] or f"{pid}.{name}" in entry["targets"]
    text = entry.get("text", "").lower()
    return any(
        re.search(rf"(?<![a-z0-9]){re.escape(v)}(?![a-z0-9])", text)
        for v in {name.lower(), name.lower().replace("_", " ")}
    )


def _feature_size(itf: dict) -> float:
    return float(itf.get("diameter_mm") or max(itf.get("size_mm") or [0]))


def ranked_interfaces(plan: dict, part: dict) -> list[dict]:
    """Named+positioned interfaces, most relevant first.

    Tiers: named in the newest request_log entry (the current prompt), then targeted by
    a `clarification` (incl. ask_user answers), then a `correction`, then any other
    mention; newer entries first within a tier. Unmentioned interfaces follow by
    size (largest first), then declared order.
    """
    log = plan.get("request_log") or []
    pid = part["id"]
    ranked = []
    for order, itf in enumerate(part.get("interfaces") or []):
        name = itf.get("name")
        if not name or not itf.get("position_mm"):
            continue
        hits = [
            (
                0
                if idx == len(log) - 1
                else {"clarification": 1, "correction": 2}.get(e.get("kind"), 3),
                -idx,
            )
            for idx, e in enumerate(log)
            if _mentions(e, pid, name)
        ]
        tier, recency = min(hits) if hits else (4, 0)
        ranked.append(((tier, recency, -_feature_size(itf), order), itf))
    ranked.sort(key=lambda r: r[0])
    return [itf for _, itf in ranked]


def fallback_cut(itf: dict) -> str:
    """`axis=value` cut through an interface, used only when its feature frame is not found."""
    pos = itf["position_mm"]
    # ponytail: axis falls back to the largest |position| component;
    # the frame (derived from the built solid) replaces this guess when it exists
    axis = (
        WALL_AXIS.get(str(itf.get("wall", "")).lower())
        or "xyz"[max(range(3), key=lambda i: abs(pos[i]))]
    )
    return f"{axis}={pos['xyz'.index(axis)]:g}"


def feature_spec(itf: dict) -> str:
    """`--feature` spec: name, centre, size hint, and the wall-guess cut as frame fallback."""
    center = ",".join(f"{v:g}" for v in itf["position_mm"])
    spec = f"name={itf['name']};center={center}"
    if itf.get("diameter_mm"):
        spec += f";diameter={itf['diameter_mm']:g}"
    elif itf.get("size_mm"):
        spec += ";size=" + ",".join(f"{v:g}" for v in itf["size_mm"])
    return f"{spec};section={fallback_cut(itf)}"


def validate_args(plan: dict, part: dict, is_final: bool = True) -> str:
    dims = part["dimensions"]
    cons = plan["constraints"]
    args = []
    if is_final:
        args += [
            f"--expected-dims {dims['w_mm']:g},{dims['d_mm']:g},{dims['h_mm']:g}",
            f"--dim-tolerance {cons['dimension_tolerance_mm']:g}",
        ]
    args += [
        f"--wall-min {cons['wall_min_mm']:g}",
        "--strict --preview --preview-dir preview --cross-sections --auto-sections",
        f"--attempts-log build/attempts.jsonl --model {part_author_model()}",
    ]
    args += [f'--feature "{feature_spec(itf)}"' for itf in ranked_interfaces(plan, part)]
    args.append("--sheet")
    return " ".join(args)


def stages(plan: dict, part: dict, override: str | None) -> list[str]:
    policy = plan.get("review_policy", "every_stage")
    complex_part = bool(part.get("interfaces")) or len(part.get("blocks_needed") or []) >= 3
    if override:
        staged = override == "staged"
    else:
        staged = policy == "every_stage" or (policy == "checkpoints" and complex_part)
    stub = policy != "minimal" and override != "autonomous"
    return (["profile_stub"] if stub else []) + (
        ["base_shape", "features", "finishing"] if staged else ["full"]
    )


def start_point(part: dict) -> str:
    index = json.loads(_read(SKILL_DIR / "templates" / "archetypes.json"))
    if part.get("archetype"):
        entry = next((a for a in index if a["name"] == part["archetype"]), None)
        if entry:
            return (
                f"Planned archetype `{entry['name']}` (`templates/{entry['file']}`): "
                f"{entry['use']} Confirm it fits the part specification; if it does not, "
                "author from scratch and record why in `decisions`."
            )
    lines = "\n".join(f"     - `{a['name']}` (`templates/{a['file']}`): {a['use']}" for a in index)
    return (
        "No planned archetype. If one of these fits the part specification, start from it; "
        "otherwise author from scratch and record in `decisions` why none fit:\n" + lines
    )


def pitfalls(attempts: Path | None) -> str:
    if not attempts:
        return ""
    counts: Counter[str] = Counter()
    seen_on: dict[str, str] = {}
    for rec in fold_attempts(_read_records(attempts)):
        for err in rec.get("error_types") or []:
            counts[err] += 1
            seen_on.setdefault(err, rec.get("part_id", "?"))
    recurring = [f"`{e}` x{n} (e.g. on {seen_on[e]})" for e, n in counts.items() if n >= 2]
    return ("Known pitfalls this session: " + "; ".join(recurring) + ".") if recurring else ""


def block_specs(part: dict) -> str:
    names = [block_name(b) for b in part.get("blocks_needed") or []]
    if not names:
        return "(none -- use raw CadQuery primitives)"
    inventory = {b["name"]: b for b in json.loads(_read(SKILL_DIR / "src/blocks/inventory.json"))}
    lines = []
    for name in names:
        b = inventory.get(name, {"use": "(not in inventory)", "params": {}})
        params = ", ".join(f"{k} ({v})" for k, v in b["params"].items())
        lines.append(f"- **{name}** -- {b['use']}\n  params: {params}")
    return "\n".join(lines)


def pose_intent(plan: dict, part: dict) -> str:
    for joint in plan.get("joints") or []:
        if (
            any(m["part"] == part["id"] for m in joint["members"])
            and plan.get("root_part") != part["id"]
        ):
            return "(mate-chained via joints: pose is derived, report `placement: null`)"
    return part.get("pose_intent") or "(none)"


def fill(template: str, values: dict[str, str]) -> str:
    """Substitute {{KEY}} placeholders in one pass, so injected text is never re-scanned."""
    left = sorted(set(re.findall(r"\{\{(\w+)\}\}", template)) - values.keys())
    if left:
        raise ValueError(f"unfilled placeholders: {', '.join(left)}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)


def part_spec(plan: dict, part: dict, shed: list[str] | tuple[str, ...] = ()) -> str:
    blocks = {block_name(b) for b in part.get("blocks_needed") or []}
    part_text = " ".join(
        [part["description"], part.get("part_notes", ""), json.dumps(part.get("interfaces"))]
    )
    textish = TEXT_RE.search(part_text)
    cq_blocks = set(blocks)
    if ADV3D_RE.search(part_text):
        cq_blocks.add("adv3d")
    if len(part.get("unions") or []) > 1:
        cq_blocks.add("multi_union")
    cq_ref = tagged_sections(_read(REF / "CadQuery Pattern Reference.md"), cq_blocks)
    cq_ref += "\n\n" + tagged_sections(_read(REF / "CadQuery Anti-Patterns.md"), cq_blocks)
    if textish:
        cq_ref += "\n\n" + _read(REF / "emboss_text.md")
    inventory = {b["name"]: b for b in json.loads(_read(SKILL_DIR / "src/blocks/inventory.json"))}
    modules = {inventory[b]["module"] for b in blocks if b in inventory}
    if modules & {"blocks.fasteners", "blocks.hardware"}:
        cq_ref += "\n\n" + _read(REF / "hardware_dims.md")
    if "blocks.gridfinity" in modules or str(part.get("archetype", "")).startswith("gridfinity"):
        cq_ref += "\n\n" + _read(REF / "gridfinity.md")
    moving = {k["moving_union"] for k in plan.get("kinematics") or []}
    extra = set(LOAD_SECTIONS) if part.get("load") else set()
    if moving & union_ids(part):
        extra.add("Flush-Fold Hinge Standoff")
    dims = part["dimensions"]
    cons = plan["constraints"]
    sections = {
        "FDM_GUIDELINES": tagged_sections(_read(REF / "FDM 3D Print Design Guidelines.md"), blocks),
        "ENGINEERING_RULES": tagged_sections(
            _read(REF / "Engineering Design Rules.md"), blocks, extra
        ),
        "CQ_REFERENCE": cq_ref,
    }
    for name in shed:
        sections[name] = (
            f"(omitted to save tokens; read {SKILL_DIR.as_posix()}/{SHED_POINTERS[name]} if needed)"
        )
    return fill(
        _read(SKILL_DIR / "prompts/part.md"),
        {
            "SKILL_DIR": SKILL_DIR.as_posix(),
            "PART_ID": part["id"],
            "PART_DESCRIPTION": part["description"],
            "W_MM": f"{dims['w_mm']:g}",
            "D_MM": f"{dims['d_mm']:g}",
            "H_MM": f"{dims['h_mm']:g}",
            "INTERFACES": json.dumps(part["interfaces"]) if part.get("interfaces") else "(none)",
            "UNIONS": ", ".join(
                u["id"] + (f" (object {u['object']})" if u.get("object") else "")
                for u in sorted(part["unions"], key=lambda u: u["id"])
            )
            if part.get("unions")
            else "(single union)",
            "POSE_INTENT": pose_intent(plan, part),
            "PART_NOTES": part.get("part_notes") or "(none)",
            "BLOCK_SPECS": block_specs(part),
            "WALL_MIN_MM": f"{cons['wall_min_mm']:g}",
            "OVERHANG_MAX_DEG": f"{cons['overhang_max_deg']:g}",
            "MATERIAL": plan["material"],
            "NOZZLE_MM": f"{plan['nozzle_mm']:g}",
            "RATIONALE_FORM": "object" if _is_load_bearing(part) else "string",
            **sections,
        },
    )


def render_builder(
    plan: dict,
    part: dict,
    override: str | None,
    attempts: Path | None,
    info: dict | None = None,
) -> tuple[str, list[str]]:
    """Builder prompt and stages; `info`, when given, receives tokens/trimmed/budget_exhausted."""
    part_stages = stages(plan, part, override)
    skill_dir = SKILL_DIR.as_posix()
    run_tool = f'uv run --project "{skill_dir}" python "{skill_dir}/src'
    validate_commands = "\n\n".join(
        f"# {stage}\n"
        + (
            f'{run_tool}/run_cadquery_model.py" \\\n'
            f"    build/{part['id']}_stub.py --preview --preview-dir preview"
            if stage == "profile_stub"
            else f'{run_tool}/step_worker.py" run \\\n'
            f"    build/{part['id']}.py -- "
            f"{validate_args(plan, part, stage == part_stages[-1])}"
        )
        for stage in part_stages
    )
    records = _read_records(attempts) if attempts else []
    attempt = plan_revision(plan, part["id"])
    errors = {
        e
        for rec in fold_attempts(records)
        if rec.get("part_id") == part["id"]
        for e in rec.get("error_types") or []
    }

    def render(shed: list[str]) -> str:
        return fill(
            _read(SKILL_DIR / "prompts/builder.md"),
            {
                "PART_ID": part["id"],
                "SKILL_DIR": SKILL_DIR.as_posix(),
                "STAGES": " -> ".join(part_stages),
                "SCOPE": part_scope(part["id"], part_stages),
                "VALIDATE_ARGS": validate_commands,
                "START_POINT": start_point(part),
                "PITFALLS": pitfalls(attempts),
                "PART_SPEC": part_spec(plan, part, shed),
            },
        )

    text, shed, exhausted = fit(
        render,
        effective_cap(load_budget(), records, part["id"], attempt),
        shed_for_attempt(attempt, errors, bool(part.get("load"))),
    )
    if info is not None:
        info.update(tokens=estimate_tokens(text), trimmed=shed, budget_exhausted=exhausted)
    return text, part_stages


def parameters_block(script: Path) -> str:
    """Top-level call-free assignments of a part script, as source lines."""
    source = _read(script)
    tree = ast.parse(source)
    lines = [
        ast.get_source_segment(source, node) or ""
        for node in tree.body
        if isinstance(node, ast.Assign)
        and all(isinstance(t, ast.Name) for t in node.targets)
        and not any(isinstance(n, ast.Call) for n in ast.walk(node.value))
    ]
    return "\n".join(lines) or "(no parameters found)"


CONNECTEDNESS_ASKED = (
    "- U1 single connected body, no detached solids. Cite a **section** crossing the\n"
    "     junctions, never an exterior panel."
)
CONNECTEDNESS_SETTLED = (
    "- U1 single connected body: **settled** by the passing step report (one solid after\n"
    "     every step). Do not ask it; record it as settled."
)


def _probed_note(part: dict, report: dict | None) -> str:
    """Interfaces whose presence/position a passing step report's plan probes settled."""
    if not report or not report.get("success"):
        return ""
    unprobed = set(report.get("unprobed_interfaces", []))
    probed = [
        i["name"]
        for i in part.get("interfaces") or []
        if i.get("name") and i.get("position_mm") and i["name"] not in unprobed
    ]
    if not probed:
        return ""
    return (
        "\n   - **Settled by plan probes** (do not ask presence, position or through-"
        f"continuity): {', '.join(probed)}. Still judge whether they look right for the intent."
    )


def _visual_questions(visual: list[dict]) -> str:
    """Audit group 2b: the oracle's `visual` statements bound to this part, one per line."""
    if not visual:
        return "(none)"
    return "\n".join(f"   - {s['id']}: {s['text']}" for s in visual)


def render_audit(
    plan: dict,
    part: dict,
    script: Path,
    previews: list[str],
    report: dict | None = None,
    visual: list[dict] | None = None,
) -> str:
    settled = bool(report and report.get("success"))
    if _is_load_bearing(part):
        if is_step_script(_read(script)):
            values = {
                b["id"]: b.get("params")
                for b in part.get("blocks_needed") or []
                if isinstance(b, dict) and "id" in b
            }
            source = "# plan instance params\n" + json.dumps(values, indent=2)
        else:
            source = parameters_block(script)
        numeric = (
            "```python\n"
            + source
            + "\n```\n\nengineering_rationale: "
            + json.dumps(part.get("engineering_rationale"))
        )
    else:
        numeric = "(not load-bearing: skip group 4)"
    return fill(
        _read(SKILL_DIR / "prompts/audit.md"),
        {
            "PART_ENTRY": "```json\n" + json.dumps(part, indent=2) + "\n```",
            "REQUEST_TEXT": scoped_request(plan, part) or "(none)",
            "PARAMETERS_BLOCK": numeric,
            "PREVIEW_PATHS": "\n".join(f"- {p}" for p in previews),
            "CONNECTEDNESS": CONNECTEDNESS_SETTLED if settled else CONNECTEDNESS_ASKED,
            "PROBED_INTERFACES": _probed_note(part, report),
            "ACCEPTANCE_VISUAL": _visual_questions(visual or []),
            "SKILL_DIR": SKILL_DIR.as_posix(),
            "SCRIPT": script.as_posix(),
        },
    )


def _inventory_lines(entries: list[dict]) -> str:
    """Planning listing: each entry's use, plan params (optional ones marked ?) and edge sets."""
    lines = []
    for e in entries:
        optional = set(e.get("optional", []))
        params = ", ".join(f"{k}{'?' if k in optional else ''}" for k in e.get("params", {}))
        edges = f"; edges: {', '.join(e['edge_sets'])}" if e.get("edge_sets") else ""
        lines.append(
            f"- **{e['name']}** ({e.get('kind', 'block')}) -- {e['use']} "
            f"Params: {params or 'none'}{edges}"
        )
    return "\n".join(lines)


def _archetype_lines(entries: list[dict]) -> str:
    """Planning listing: use plus the instances the archetype's plan part needs."""
    lines = []
    for e in entries:
        instances = ", ".join(f"{b['id']}={b['name']}" for b in e["part"]["blocks_needed"])
        lines.append(
            f"- **{e['name']}** (`templates/{e['file']}`) -- {e['use']} Instances: {instances}"
        )
    return "\n".join(lines)


def _index_lines(entries: list[dict], with_file: bool) -> str:
    if with_file:
        return "\n".join(
            f"- **{e['name']}** (`templates/{e['file']}`) -- {e['use']}" for e in entries
        )
    return "\n".join(f"- **{e['name']}** -- {e['use']}" for e in entries)


CAD_INTENT_NOTE = (
    'design_intent is "cad": model nominal geometry exactly as the request or drawing gives '
    'it. Copy `design_intent: "cad"` to the plan\'s top level. Set every interface '
    "`clearance_mm` to 0 unless the request states one; skip rule 4's clearance table and "
    "material allowances, the FDM Design Guidelines, and wall, overhang, bridge and fin "
    "rules. Printer constraints stay in the plan only as schema-required values."
)

NO_PROFILE_NOTE = (
    "(none -- take printer, material, nozzle, and constraints from the user's Phase 1 answers)"
)


def render_planning(
    request: str, plan: dict | None, profile_path: Path
) -> tuple[str, str, list[str]]:
    """Returns (rendered text, profile status, profile errors)."""
    inventory = json.loads(_read(SKILL_DIR / "src/blocks/inventory.json"))
    archetypes = json.loads(_read(SKILL_DIR / "templates/archetypes.json"))
    blocks = {
        block_name(b)
        for part in (plan or {}).get("parts", [])
        for b in part.get("blocks_needed") or []
    }
    fdm = tagged_sections(
        _read(REF / "FDM 3D Print Design Guidelines.md"), blocks, scope="planning"
    )

    profile_errors: list[str] = []
    if not profile_path.is_file():
        status = "absent"
        profile_text = NO_PROFILE_NOTE
    else:
        profile_errors = validate_profile(str(profile_path))
        if profile_errors:
            status = "invalid"
            profile_text = NO_PROFILE_NOTE
        else:
            profile = json.loads(_read(profile_path))
            status = "loaded"
            profile_text = json.dumps(
                {
                    k: profile[k]
                    for k in (
                        "printer",
                        "material",
                        "nozzle_mm",
                        "constraints",
                        "build_volume_mm",
                        "fit_clearance_mm",
                        "horizontal_hole_allowance_mm",
                        "design_intent",
                    )
                    if k in profile
                },
                indent=2,
            )
            if profile.get("design_intent") == "cad":
                profile_text += "\n\n" + CAD_INTENT_NOTE
                fdm = "(omitted: design_intent is cad)"

    text = fill(
        _read(SKILL_DIR / "prompts/planning.md"),
        {
            "USER_REQUEST": request,
            "BLOCK_INVENTORY": _inventory_lines(inventory),
            "ARCHETYPE_INDEX": _archetype_lines(archetypes),
            "FDM_GUIDELINES": fdm,
            "ENGINEERING_RULES": tagged_sections(_read(REF / "Engineering Design Rules.md"), set()),
            "PRINTER_PROFILE": profile_text,
            "SKILL_DIR": SKILL_DIR.as_posix(),
            "ACCEPTANCE": acceptance_block(Path(oracle.ACCEPTANCE_FILE)),
        },
    )
    return text, status, profile_errors


def acceptance_block(path: Path) -> str:
    """Planning listing of acceptance.json statements, or a note that there are none."""
    doc = oracle.load(path)
    if not doc:
        return "Acceptance statements: (none -- omit `acceptance_bindings` and `acceptance_ts`)"
    return "Acceptance statements:\n\n```json\n" + json.dumps(doc["statements"], indent=2) + "\n```"


def render_research(targets: str, known: str | None) -> str:
    return fill(
        _read(SKILL_DIR / "prompts/research.md"),
        {
            "LOOKUP_TARGETS": targets,
            "KNOWN_CONTEXT": known.strip() if known and known.strip() else "(none)",
            "SKILL_DIR": SKILL_DIR.as_posix(),
        },
    )


def sourcing_corpus() -> str:
    """The 'Phase 0 sourcing corpus' section of reference/Block_Sources.md."""
    md = _read(SKILL_DIR / "reference/Block_Sources.md")
    section = re.search(r"(?m)^## 2\. Phase 0 sourcing corpus\n(.*)", md, re.DOTALL)
    return section.group(1).strip() if section else "(none)"


def render_sourcing(request: str) -> str:
    return fill(
        _read(SKILL_DIR / "prompts/sourcing.md"),
        {
            "REQUEST_TEXT": request,
            "SOURCING_CORPUS": sourcing_corpus(),
        },
    )


def render_oracle(request: str) -> str:
    """Oracle prompt: the Phase 1 request only, never plan content."""
    return fill(
        _read(SKILL_DIR / "prompts/oracle.md"),
        {"ORACLE_REQUEST": request, "SKILL_DIR": SKILL_DIR.as_posix()},
    )


def agent_model_alias(model_id: str) -> str:
    """Agent-tool alias for a model id (first family name it contains), else the id."""
    return next((a for a in ("fable", "opus", "sonnet", "haiku") if a in model_id), model_id)


def main(argv: list[str] | None = None) -> int:  # noqa: PLR0911, PLR0915
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="kind", required=True)
    for name in ("builder", "audit"):
        p = sub.add_parser(name)
        p.add_argument("--plan", required=True)
        p.add_argument("--part", required=True)
        p.add_argument("--out")
    sub.choices["builder"].add_argument("--override", choices=["autonomous", "staged"])
    sub.choices["builder"].add_argument("--attempts", type=Path)
    sub.choices["audit"].add_argument("--script", required=True, type=Path)
    sub.choices["audit"].add_argument("--previews", required=True, nargs="+")
    sub.choices["audit"].add_argument(
        "--step-report", type=Path, help="the builder's last step_worker.py run report"
    )

    p = sub.add_parser("planning")
    p.add_argument("--request-file", required=True, type=Path)
    p.add_argument("--plan", type=Path)
    p.add_argument("--profile", type=Path, default=Path("profile.json"))
    p.add_argument("--out")

    p = sub.add_parser("research")
    p.add_argument("--targets-file", required=True, type=Path)
    p.add_argument("--known-file", type=Path)
    p.add_argument("--out")

    p = sub.add_parser("sourcing")
    p.add_argument("--request-file", required=True, type=Path)
    p.add_argument("--out")

    p = sub.add_parser("oracle")
    p.add_argument("--request-file", required=True, type=Path)
    p.add_argument("--out")

    args = parser.parse_args(argv)
    extra: dict = {}

    if args.kind in ("builder", "audit"):
        plan = json.loads(_read(Path(args.plan)))
        part = next((p for p in plan["parts"] if p["id"] == args.part), None)
        if part is None:
            print(f"render_prompt: no part '{args.part}' in {args.plan}", file=sys.stderr)
            return 1
        try:
            if args.kind == "builder":
                text, part_stages = render_builder(plan, part, args.override, args.attempts, extra)
                out = Path(args.out or f"build/{part['id']}_prompt.txt")
                extra["stages"] = part_stages
                extra["model"] = part_author_model()
            else:
                report = json.loads(_read(args.step_report)) if args.step_report else None
                doc = oracle.load(oracle.acceptance_for(args.plan))
                visual = oracle.visual_statements(doc, plan, part["id"])
                text = render_audit(plan, part, args.script, args.previews, report, visual)
                out = Path(args.out or f"build/{part['id']}_audit_prompt.txt")
        except ValueError as exc:
            print(f"render_prompt: {exc}", file=sys.stderr)
            return 1
    elif args.kind == "planning":
        plan = json.loads(_read(args.plan)) if args.plan else None
        try:
            text, status, errors = render_planning(_read(args.request_file), plan, args.profile)
        except ValueError as exc:
            print(f"render_prompt: {exc}", file=sys.stderr)
            return 1
        out = Path(args.out or "build/planning_prompt.txt")
        extra["profile"] = status
        if errors:
            extra["profile_errors"] = errors
    elif args.kind == "research":
        try:
            text = render_research(
                _read(args.targets_file), _read(args.known_file) if args.known_file else None
            )
        except ValueError as exc:
            print(f"render_prompt: {exc}", file=sys.stderr)
            return 1
        out = Path(args.out or "build/research_prompt.txt")
    elif args.kind == "oracle":
        try:
            text = render_oracle(_read(args.request_file))
        except ValueError as exc:
            print(f"render_prompt: {exc}", file=sys.stderr)
            return 1
        out = Path(args.out or "build/oracle_prompt.txt")
    else:
        try:
            text = render_sourcing(_read(args.request_file))
        except ValueError as exc:
            print(f"render_prompt: {exc}", file=sys.stderr)
            return 1
        out = Path(args.out or "build/sourcing_prompt.txt")

    extra.setdefault(
        "model",
        role_model({"audit": "auditor", "planning": "planner"}.get(args.kind, args.kind)),
    )
    model = extra["model"]
    assert isinstance(model, str)
    extra["agent_model"] = agent_model_alias(model)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(json.dumps({"out": out.as_posix(), "chars": len(text), **extra}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
