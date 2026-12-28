"""Fit gauge: print a small piece of a finished part around one fit interface.

Usage:
    python3 fit_gauge.py suggest [--dir .]
    python3 fit_gauge.py cut <part> <interface> [--union ID] [--margin MM] [--dir .]

`cut` intersects the part's own finished solid, in its accepted print pose, with a cube
around one `interfaces[]` entry and writes it to out/gauge/. `suggest` lists the fit
interfaces (`clearance_mm` declared) of parts heavy enough to be worth testing first.
Both print one JSON object; exit 0 on success, 1 on failure. Contract: reference/scripts.md.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import sys
from pathlib import Path

from freshness import is_stale
from units import InputFileError, is_copy, part_union_ids, read_json

# Solid weight (100% infill, from the quality gate) from which a gauge is worth offering.
MIN_PART_WEIGHT_G = 50.0
DEFAULT_MARGIN_MM = 5.0
# A gauge above this share of the part's volume saves little.
MAX_VOLUME_FRACTION = 0.5


class GaugeError(Exception):
    def __init__(self, type_: str, message: str, hint: str):
        super().__init__(message)
        self.issue = {"type": type_, "message": message, "hint": hint}


def _find_part(plan: dict, part_id: str) -> dict:
    parts = {p["id"]: p for p in plan.get("parts", [])}
    if part_id not in parts:
        raise GaugeError(
            "part_not_found",
            f"no part '{part_id}' in the plan; parts: {', '.join(parts)}",
            "Use one of the listed part ids.",
        )
    return parts[part_id]


def _label(index: int, iface: dict) -> str:
    return iface.get("name") or str(index)


def _find_interface(part: dict, key: str) -> tuple[str, dict]:
    """(label, entry) of the interface named `key`, or at zero-based index `key`."""
    ifaces = part.get("interfaces", [])
    for i, iface in enumerate(ifaces):
        if iface.get("name") == key or (str(i) == key and not iface.get("name")):
            return _label(i, iface), iface
    valid = ", ".join(_label(i, x) for i, x in enumerate(ifaces)) or "(none)"
    raise GaugeError(
        "interface_not_found",
        f"part '{part['id']}' has no interface '{key}'; interfaces: {valid}",
        "Use an interface name, or the index of an unnamed one.",
    )


def _missing_fields(iface: dict) -> list[str]:
    missing = [] if "position_mm" in iface else ["position_mm"]
    if "diameter_mm" not in iface and "size_mm" not in iface:
        missing.append("diameter_mm or size_mm")
    return missing


def _find_union(part: dict, union: str | None) -> str:
    ids = part_union_ids(part)
    if union is None and len(ids) == 1:
        return ids[0]
    if union in ids:
        return union
    raise GaugeError(
        "union_required",
        f"part '{part['id']}' has the unions: {', '.join(ids)}",
        "Pass one of them with --union.",
    )


def _accepted_orientations(root: Path, uid: str, script: Path) -> dict:
    path = root / "build" / "orientations.json"
    accepted = read_json(str(path), "orientations.json") if path.is_file() else {}
    if uid not in accepted:
        raise GaugeError(
            "orientation_missing",
            f"no accepted print orientation for '{uid}' in {path}",
            "Run print orientation for the part first.",
        )
    if script.is_file() and is_stale(accepted[uid].get("source_script_hash"), str(script)):
        raise GaugeError(
            "orientation_stale",
            f"{script.name} changed after the orientation of '{uid}' was accepted",
            "Re-run print orientation for the part, then cut again.",
        )
    return accepted


def _preferred_format(root: Path) -> str:
    path = root / "profile.json"
    profile = read_json(str(path), "profile.json")
    fmt = (profile.get("slicer") or {}).get("preferred_format")
    if not fmt:
        raise GaugeError(
            "profile_invalid",
            f"{path} has no slicer.preferred_format",
            "Set slicer.preferred_format in profile.json.",
        )
    return fmt


def _posed_solid(plan: dict, part: dict, uid: str, root: Path, accepted: dict):
    """The union's finished geometry as build.py delivers it (print pose)."""
    from placement import apply_cq
    from write_assembly import load_part_unions

    parts_by_id = {p["id"]: p for p in plan["parts"]}
    script_rotate = None if is_copy(part) else (accepted.get(part["id"]) or {}).get("rotate")
    try:
        unions = load_part_unions(part, parts_by_id, str(root / "build"), script_rotate)[2]
        wp = dict(unions)[uid]
    except Exception as exc:
        raise GaugeError(
            "script_error",
            f"{type(exc).__name__}: {exc}",
            "Fix the part script; run it with run_cadquery_model.py for details.",
        ) from exc
    return apply_cq(wp, {"rotate": accepted[uid]["rotate"]})


def _cut_solid(posed, iface: dict, rotate: list, margin: float):
    """(gauge solid resting on Z = 0, its share of the part's volume)."""
    import cadquery as cq

    from placement import apply_cq, transform_point

    size = iface.get("diameter_mm") or math.hypot(*iface["size_mm"])
    edge = size + 2 * margin
    center = transform_point(iface["position_mm"], {"rotate": rotate})
    box = cq.Workplane("XY").box(edge, edge, edge).translate(center)
    solids = posed.intersect(box, clean=False).solids().vals()
    if not solids:
        raise GaugeError(
            "gauge_empty",
            "the box around the interface does not touch the part",
            "Check the interface's position_mm in the plan.",
        )
    if len(solids) > 1:
        raise GaugeError(
            "gauge_disconnected",
            f"the box cuts {len(solids)} loose pieces",
            f"Retry with a larger --margin (was {margin:g} mm).",
        )
    zmin = solids[0].BoundingBox().zmin
    gauge = apply_cq(cq.Workplane(obj=solids[0]), {"translate_mm": [0, 0, -zmin]})
    if not gauge.val().isValid():
        raise GaugeError(
            "gauge_invalid", "the cut solid is not valid", "Retry with a different --margin."
        )
    total = sum(s.Volume() for s in posed.solids().vals())
    return gauge, gauge.val().Volume() / total


def cut(
    part_id: str,
    interface: str,
    root: str | Path = ".",
    union: str | None = None,
    margin: float = DEFAULT_MARGIN_MM,
) -> dict:
    """Write one gauge; return the JSON result. Writes nothing on failure."""
    out: dict = {
        "success": False,
        "errors": [],
        "warnings": [],
        "file": None,
        "clearance_mm": None,
        "bbox_mm": None,
        "volume_fraction": None,
    }
    root = Path(root).resolve()
    try:
        plan = read_json(str(root / "BUILD_PLAN.json"), "BUILD_PLAN.json")
        part = _find_part(plan, part_id)
        label, iface = _find_interface(part, interface)
        if missing := _missing_fields(iface):
            raise GaugeError(
                "interface_not_measurable",
                f"interface '{label}' has no {', '.join(missing)}",
                f"Add {', '.join(missing)} to the interface in BUILD_PLAN.json.",
            )
        uid = _find_union(part, union)
        source = part["copy_of"]["part"] if is_copy(part) else part["id"]
        accepted = _accepted_orientations(root, uid, root / "build" / f"{source}.py")
        fmt = _preferred_format(root)
        posed = _posed_solid(plan, part, uid, root, accepted)
        gauge, fraction = _cut_solid(posed, iface, accepted[uid]["rotate"], margin)

        from exporters import export_loaded

        stem = f"{uid}_{label}"
        paths = export_loaded(gauge, stem, [fmt], str(root / "out" / "gauge"))
    except GaugeError as exc:
        out["errors"].append(exc.issue)
        return out
    except InputFileError as exc:
        out["errors"].append(
            {"type": "file_error", "message": exc.message, "hint": "Check the project files."}
        )
        return out

    bb = gauge.val().BoundingBox()
    if fraction > MAX_VOLUME_FRACTION:
        out["warnings"].append(
            {
                "type": "gauge_not_small",
                "message": f"the gauge is {fraction:.0%} of the part's volume",
                "hint": "A smaller --margin may help; otherwise printing the part may be as quick.",
            }
        )
    out.update(
        success=True,
        file=Path(paths[0]).as_posix(),
        clearance_mm=iface.get("clearance_mm"),
        bbox_mm={"x_mm": round(bb.xlen, 2), "y_mm": round(bb.ylen, 2), "z_mm": round(bb.zlen, 2)},
        volume_fraction=round(fraction, 3),
    )
    return out


def _part_weight(root: Path, part: dict) -> float | None:
    """Solid weight of the whole part from its unions' quality-gate reports."""
    weights = []
    for uid in part_union_ids(part):
        path = root / "build" / f"{uid}.quality_gate.json"
        if not path.is_file():
            continue
        recipe = read_json(str(path), "quality gate report").get("print_recipe") or {}
        if recipe.get("estimated_weight_g") is not None:
            weights.append(recipe["estimated_weight_g"])
    return max(weights, default=None)


def _suggest_part(root: Path, part: dict, out: dict) -> None:
    fits = [
        (i, x)
        for i, x in enumerate(part.get("interfaces", []))
        if "clearance_mm" in x and x.get("type") != "clearance_opening"
    ]
    if is_copy(part) or not fits:
        return
    weight = _part_weight(root, part)
    if weight is None:
        out["skipped"].append(
            {"part": part["id"], "reason": "no part weight in a quality-gate report"}
        )
        return
    if weight < MIN_PART_WEIGHT_G:
        return
    unions = part_union_ids(part)
    for i, iface in fits:
        label = _label(i, iface)
        if missing := _missing_fields(iface):
            reason = f"interface has no {', '.join(missing)}"
            out["skipped"].append({"part": part["id"], "interface": label, "reason": reason})
            continue
        out["suggestions"].append(
            {
                "part": part["id"],
                "interface": label,
                "type": iface.get("type"),
                "clearance_mm": iface["clearance_mm"],
                "part_weight_g": weight,
                **({"unions": unions} if len(unions) > 1 else {}),
            }
        )


def suggest(root: str | Path = ".") -> dict:
    """Fit interfaces worth a gauge. Reads JSON only; runs no part script."""
    out: dict = {"success": False, "errors": [], "suggestions": [], "skipped": []}
    root = Path(root).resolve()
    try:
        plan = read_json(str(root / "BUILD_PLAN.json"), "BUILD_PLAN.json")
        if plan.get("design_intent") != "cad":
            for part in plan.get("parts", []):
                _suggest_part(root, part, out)
    except InputFileError as exc:
        out["errors"].append(
            {"type": "file_error", "message": exc.message, "hint": "Check the project files."}
        )
        return out
    out["success"] = True
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    cp = sub.add_parser("cut", help="write a gauge for one interface to out/gauge/")
    cp.add_argument("part", help="part id")
    cp.add_argument("interface", help="interface name, or zero-based index of an unnamed one")
    cp.add_argument("--union", help="union id, required for a multi-union part")
    cp.add_argument("--margin", type=float, default=DEFAULT_MARGIN_MM, help="mm around the feature")
    sp = sub.add_parser("suggest", help="list interfaces worth a gauge")
    for p in (cp, sp):
        p.add_argument("--dir", default=".", help="project root")
    args = ap.parse_args(argv)
    if args.command == "cut" and args.margin < 0:
        ap.error("--margin must not be negative")
    # A part script may print; stdout carries only the JSON.
    with contextlib.redirect_stdout(sys.stderr):
        if args.command == "cut":
            result = cut(args.part, args.interface, args.dir, args.union, args.margin)
        else:
            result = suggest(args.dir)
    print(json.dumps(result, indent=2))
    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())
