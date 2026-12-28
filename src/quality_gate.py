#!/usr/bin/env python3
"""
Quality gate for the CAD skill build pipeline.

Runs these checks against the final model script:
  1. Wrapper DFM checks (thin walls, non-manifold edges) via run_cadquery_model.py
  2. Geometry + overhang analysis via trimesh (in-process)
  3. Kinematic range-of-motion sweep when the plan declares joints via kinematic_check.py
  4. Plate clearance: co-plated unions must keep a gap above one layer height or they
     fuse in the print via plate_clearance_check.py
  5. Keep-out zones: no union may intrude on a declared keep-out zone, excluding the
     zone's own declaring part, via keep_out_check.py

Aggregates issues with severity (error/warning) and emits a report. The gate only
reports; it never rewrites a script. On a clean pass emits a print recipe JSON.

Usage:
    python3 quality_gate.py --script build/body.py --plan BUILD_PLAN.json
    python3 quality_gate.py --script build/body.py --plan BUILD_PLAN.json --stl build/body.stl
"""

import argparse
import ast
import contextlib
import json
import math
import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

SKILL_ROOT = os.path.dirname(os.path.abspath(__file__))
# Call names that satisfy the hinge-guard-lint stage (see _run_hinge_guard_stage): a
# hinge-associated union's script must call one of these, whether imported bare
# (`verify_seated(...)`) or via attribute access (`cq_verify.verify_seated(...)`).
_HINGE_GUARD_CALL_NAMES = {"verify_seated", "verify_backed", "pin_hinge"}
# Up-facing gentle-incline area (mm^2) below which the cosmetic-slope finding is suppressed
# as trivial. Advisory only, so this is tunable without affecting pass/fail.
COSMETIC_SLOPE_MIN_AREA_MM2 = 20.0

# Per-type overrides for the caller's routing action, keyed by finding `type`. Every
# type not listed here takes the severity default (see _DEFAULT_ACTION): a single
# mechanical fix isn't the right response for these -- see design.md's Decisions.
_ACTION_OVERRIDE = {
    "stale_artifact": "re_export",
    "motion_collision": "ask_user",
    "range_exceeds_limit": "ask_user",
    "contact_limited_stop": "ask_user",
}
_DEFAULT_ACTION = {"error": "fix", "warning": "warn_only", "info": "warn_only"}


# Findings about printability only; dropped when the plan's design_intent is "cad".
PRINT_ONLY_TYPES = frozenset(
    {
        "thin_interface",
        "sliver_fin",
        "bridges_detected",
        "overhang_exceeded",
        "brim_recommended",
        "vertical_feature_below_layer",
        "fin_hint",
        "designed_support",
        "build_volume_exceeded",
        "floating_region",
        "hole_ceiling",
        "thin_pin",
        "small_text",
    }
)


def _classify_action(issue: dict) -> str:
    """Caller-routing action for a finding, derived from its `type` and `severity`."""
    return _ACTION_OVERRIDE.get(issue["type"], _DEFAULT_ACTION[issue["severity"]])


# ---------------------------------------------------------------------------
# DFM check via wrapper
# ---------------------------------------------------------------------------


def _material_density(material: str | None) -> float:
    """density_g_cm3 for `material` from material_properties.json, else PLA's."""
    with open(os.path.join(SKILL_ROOT, "material_properties.json"), encoding="utf-8") as f:
        materials = json.load(f)["materials"]
    entry = materials.get(material) or materials["PLA"]
    return entry["density_g_cm3"]


def _run_wrapper_check(
    script_path: str, plan: dict
) -> tuple[list[dict], str | None, dict | None, list[str]]:
    """Run run_cadquery_model.py DFM checks; return list of issue dicts.

    The 4th element is every union STL the wrapper produced (`data["stls"]`), not just
    the first (`data["stl"]`) -- a multi-union part's overhang/watertightness analysis
    must cover every union, not only the one `stl` happens to point at.
    """
    constraints = plan.get("constraints", {})
    stem = os.path.splitext(os.path.basename(script_path))[0]
    part: dict = next((p for p in plan.get("parts", []) if p["id"] == stem), {})
    # Weight estimate uses the part's material; per-union densities within one part are not split.
    material = part.get("material") or plan.get("material")
    # Line width approximates nozzle diameter * 1.1; drives the brittle thin-wall
    # threshold in the wrapper's thin-interface check.
    line_width = round(plan.get("nozzle_mm", 0.4) * 1.1, 2)
    # design_intent "cad": no --wall-min, so the wrapper's thin-interface check stays off
    thin_args = (
        []
        if plan.get("design_intent") == "cad"
        else [
            "--wall-min",
            str(constraints.get("wall_min_mm", 1.2)),
            "--line-width",
            str(line_width),
        ]
    )
    cmd = [
        sys.executable,
        os.path.join(SKILL_ROOT, "run_cadquery_model.py"),
        script_path,
        *thin_args,
        "--density",
        str(_material_density(material)),
        "--material",
        material or "PLA",
        "--deliver",
        "--formats",
        "stl",
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = SKILL_ROOT + os.pathsep + env.get("PYTHONPATH", "")
    env["CQ_HISTORY_SKIP"] = "1"  # the gate runs accepted scripts, not edits

    result = subprocess.run(cmd, capture_output=True, text=True, env=env)
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return (
            [
                {
                    "source": "wrapper",
                    "severity": "error",
                    "type": "wrapper_error",
                    "message": "Wrapper produced no JSON output",
                    "hint": result.stdout + result.stderr,
                }
            ],
            None,
            None,
            [],
        )

    # The wrapper's own success=False (script crashed / produced no valid geometry)
    # overrides the type allowlist below -- every error from a failed run is blocking,
    # not just the types this list happens to enumerate.
    run_failed = data.get("success") is False

    issues = []
    for err in data.get("errors", []):
        severity = (
            "error"
            if run_failed
            or err["type"]
            in (
                "non_manifold_edge",
                "non_watertight",
                "occ_exception",
                "construction_error",
                "command_not_done",
                "fillet_failure",
                "null_object",
                "index_out_of_range",
                "type_mismatch",
                "dimension_mismatch",
                "disconnected_body",
                "mesh_load_error",
                "thin_interface_check_error",
                "check_failed",
            )
            else "warning"
        )
        issues.append(
            {
                "source": "wrapper",
                "severity": severity,
                "type": err["type"],
                "message": err.get("message", err.get("hint", "")),
                "hint": err.get("hint", ""),
            }
        )
    if run_failed and not issues:
        issues.append(
            {
                "source": "wrapper",
                "severity": "error",
                "type": "run_failed",
                "message": "wrapper reported success=False with no structured errors",
                "hint": data.get("stderr", ""),
            }
        )

    # Expose STL path for downstream MCP checks
    stl_path: str | None = data.get("stl")
    return issues, stl_path, data.get("geometry"), data.get("stls") or []


# ---------------------------------------------------------------------------
# Geometry + overhang analysis (trimesh, in-process)
# ---------------------------------------------------------------------------


def _clearance_opening_zones(plan: dict, part: dict, rotate: list[dict] | None) -> list[dict]:
    """Print-pose `{center, radius_mm}` for each of `part`'s `clearance_opening`
    interfaces (see documentation/todo-case-history.md#hitstertower-oversupport).

    `position_mm` is the interface's center in the part's build pose, the frame of the
    wrapper's STL (no `placement`); it gets the same print orientation `rotate` as
    `_analyze_stl`'s posed mesh, so it lands in the same frame as `overhang_metrics`'
    `worst_location_xyz_mm`.
    `radius_mm` is the opening's half-diagonal (from `size_mm`) plus a small margin
    for tessellation/rounding slop; unsized openings fall back to a fixed radius.
    """
    from placement import transform_direction

    zones = []
    for interface in part.get("interfaces", []):
        if interface.get("type") != "clearance_opening":
            continue
        position = interface.get("position_mm")
        if position is None:
            continue
        center = tuple(position)
        if rotate:
            center = transform_direction(center, {"rotate": rotate})
        size = interface.get("size_mm")
        radius = math.hypot(*(s / 2 for s in size)) + 1.0 if size else 5.0
        zones.append({"center": center, "radius_mm": radius, "name": interface.get("name")})
    return zones


def _fin_hint_issues(
    stl_path: str, overhang_deg: float, rotate: list[dict] | None, bridge_max_mm: float
) -> list[dict]:
    """A `fin_hint` info issue listing suggested breakaway fins (advisory; never blocking)."""
    try:
        import trimesh

        from fin_placement import suggest_fins, to_build_pose

        tm = trimesh.load(stl_path, force="mesh")
        if rotate:
            from placement import to_matrix

            tm.apply_transform(to_matrix({"rotate": rotate}))
        fins = suggest_fins(tm, overhang_deg, bridge_max_mm)
        if rotate:
            fins = to_build_pose(fins, rotate)
    except Exception:  # advisory only: a failed hint must never fail the gate
        return []
    if not fins:
        return []
    return [
        {
            "source": "geometry",
            "severity": "info",
            "type": "fin_hint",
            "message": f"{len(fins)} overhang region(s) could take a designed-in breakaway fin",
            "hint": (
                "Optional: build each with blocks.breakaway_fin + place_fin (see "
                "reference/support_fins.md) as a `sacrificial` union, or set "
                "constraints.fin_hints=false in BUILD_PLAN.json to silence this."
            ),
            "fins": fins,
        }
    ]


def _through_hole_issues(
    part: dict | None,
    stls: list[str],
    approved: int | None = None,
    cad: bool = False,
) -> list[dict]:
    """Built b1 (summed mesh genus) vs the part's planned b1.

    Planned is the plan-approval record when `approved` is given, else the live sum of
    interfaces[].through_count. Runs under CAD intent (missing count = 0) or when an
    interface declares through_count; skipped when any union mesh is not watertight
    (non_watertight already reports that)."""
    counts = [
        i["through_count"] for i in (part or {}).get("interfaces", []) if "through_count" in i
    ]
    if not (counts or cad or approved is not None) or not stls:
        return []
    from mesh_io import genus, load_mesh

    meshes = []
    for stl in stls:
        try:
            tm = load_mesh(stl)
        except ValueError:
            return []
        if not tm.is_watertight:
            return []
        meshes.append(tm)
    plan_b1 = sum(counts)
    planned, built = (plan_b1 if approved is None else approved), sum(genus(m) for m in meshes)
    if planned == built:
        return []
    issue = {
        "source": "geometry",
        "severity": "error",
        "type": "through_hole_count_mismatch",
        "planned_b1": planned,
        "built_b1": built,
        "message": f"Built solid has {built} through opening(s); the plan's "
        f"interfaces[].through_count sums to {planned}",
        "hint": "Too many: a planned blind (tapped/depth) hole was cut through, or a cut "
        "broke through a wall. Too few: a planned through hole stops short of the far "
        "face or two openings merged.",
    }
    if approved is not None and plan_b1 != approved:
        issue["approved_b1"] = approved
        issue["plan_b1"] = plan_b1
        issue["message"] = (
            f"Built solid has {built} through opening(s); the plan approved {approved} but "
            f"interfaces[].through_count now sums to {plan_b1} (plan changed after approval)"
        )
        issue["hint"] = (
            "Fix the part script to match the approved count. Changing through_count "
            "means re-approving the plan, which voids every accepted part."
        )
    return [issue]


def _approved_b1(plan_path: str) -> dict[str, int]:
    """Planned b1 per part from the journal beside the plan ({} when there is none)."""
    from pipeline import approved_b1

    return approved_b1(Path(plan_path).resolve().parent)


def _designed_support_issue(fin_stls: list[str]) -> dict:
    """One `designed_support` info issue for the plan's sacrificial (fin) unions."""
    import trimesh

    volume = 0.0
    for p in fin_stls:
        with contextlib.suppress(Exception):
            volume += abs(float(cast(trimesh.Trimesh, trimesh.load(p, force="mesh")).volume))
    return {
        "source": "geometry",
        "severity": "info",
        "type": "designed_support",
        "message": (
            f"{len(fin_stls)} sacrificial support union(s), {volume:.1f} mm3 of fin material "
            "(dimensions not yet print-tested)"
        ),
        "hint": "Sacrificial unions are skipped by overhang, sliver, thin-region and brim checks.",
        "fin_union_count": len(fin_stls),
        "fin_volume_mm3": round(volume, 3),
    }


def _analyze_stl(
    stl_path: str,
    overhang_deg: float,
    rotate: list[dict] | None = None,
    clearance_zones: list[dict] | None = None,
    bridge_max_mm: float = 10.0,
    layer_height_mm: float | None = None,
    limits: dict | None = None,
) -> list[dict]:
    """Analyze STL geometry and overhangs using trimesh. Returns issues.

    ``limits`` is `units.printer_limits`' dict; a missing value skips only the check that
    needs it (build volume, thin pin, small text).

    ``rotate`` is the chosen print orientation's `[{axis, angle_deg}, ...]` steps
    (``print_orientation.py``'s `rotate`, same convention as `placement`). The STL is
    exported in the part's authored/placement frame, so the overhang test would
    otherwise judge a face that the optimizer rotated onto the bed (or into a wall)
    as if it printed in the authored pose -- a false positive whenever the two frames
    differ. Applying the steps here evaluates overhang at the pose that actually prints.
    """
    try:
        import trimesh
    except ImportError as exc:
        return [
            {
                "source": "geometry",
                "severity": "warning",
                "type": "check_skipped",
                "message": f"trimesh/numpy not available: {exc}",
                "hint": "pip install trimesh numpy",
            }
        ]

    try:
        tm = trimesh.load(stl_path, force="mesh")
        if rotate:
            from placement import to_matrix

            tm.apply_transform(to_matrix({"rotate": rotate}))
    except Exception as exc:
        return [
            {
                "source": "geometry",
                "severity": "error",
                "type": "mesh_load_error",
                "message": f"Failed to load STL: {exc}",
                "hint": "Check that the STL was exported correctly.",
            }
        ]

    issues: list[dict] = []

    if not hasattr(tm, "faces") or len(tm.faces) == 0:
        issues.append(
            {
                "source": "geometry",
                "severity": "error",
                "type": "invalid_geometry",
                "message": "STL has no triangles",
                "hint": "Check for degenerate faces or zero-volume bodies.",
            }
        )
        return issues

    if not tm.is_watertight:  # type: ignore[attr-defined]
        issues.append(
            {
                "source": "geometry",
                "severity": "error",
                "type": "non_watertight",
                "message": "Mesh is not watertight",
                "hint": "Close all open edges before printing.",
            }
        )

    # Fins: adjacent faces folded back on each other (zero-thickness slivers left where
    # separately built solids, e.g. spandrel/prism fillets, don't mate). A valid,
    # watertight mesh can still have them, and slicers draw them as spikes.
    from mesh_io import fold_metrics

    folds = fold_metrics(tm)
    if folds["count"]:
        spots = "; ".join(
            "({:.1f}, {:.1f}, {:.1f})".format(*c["location_xyz_mm"]) for c in folds["clusters"]
        )
        issues.append(
            {
                "source": "geometry",
                "severity": "warning",
                "type": "sliver_fin",
                "message": (
                    f"{folds['count']} fin/knife-edge fold(s), sharpest "
                    f"{folds['sharpest_deg']:.1f} deg interior, at (mm): {spots}"
                ),
                "hint": (
                    "Two solids meet in a zero-thickness sliver: typically a tangent "
                    "(spandrel/prism) fillet whose razor-thin tip runs past the wall it sits "
                    "on (tapered or chamfered ribs), or solids ending flush. End the fillet "
                    "where the wall is still deeper than the fillet radius plus any chamfer, "
                    "or use .edges(...).fillet() on the selected edge."
                ),
                "fold_count": folds["count"],
                "sharpest_interior_deg": folds["sharpest_deg"],
                "locations_xyz_mm": [c["location_xyz_mm"] for c in folds["clusters"]],
                "min_face_area_mm2": min(c["min_face_area_mm2"] for c in folds["clusters"]),
            }
        )

    # Overhang: faces whose normals point downward (nz < 0). Faces with overhang
    # angle strictly greater than overhang_deg need support. Shared definition with
    # the print-orientation optimizer (mesh_io.overhang_metrics).
    from mesh_io import overhang_metrics

    metrics = overhang_metrics(tm, overhang_deg, bridge_max_mm)
    if metrics["bridge_count"]:
        issues.append(
            {
                "source": "geometry",
                "severity": "info",
                "type": "bridges_detected",
                "message": (
                    f"{metrics['bridge_count']} bridge(s) up to {bridge_max_mm:g} mm over "
                    f"{metrics['bridge_area_mm2']:.1f} mm2 -- printable without support"
                ),
                "hint": "Bridges are not counted as overhangs.",
                "bridge_area_mm2": metrics["bridge_area_mm2"],
            }
        )
    if metrics["worst_angle_deg"] is not None:
        overhang_area = metrics["overhang_area_mm2"]
        worst_angle = metrics["worst_angle_deg"]
        location = metrics["worst_location_xyz_mm"]
        zone = next(
            (
                z
                for z in (clearance_zones or [])
                if math.dist(location, z["center"]) <= z["radius_mm"]
            ),
            None,
        )
        if zone:
            severity = "info"
            message = (
                f"Worst overhang {worst_angle:.1f}° exceeds limit {overhang_deg}° over "
                f"{overhang_area:.1f} mm² of faces, at the declared clearance opening "
                f"'{zone['name']}'"
            )
            hint = (
                "This overhang bounds a declared clearance_opening interface -- see the "
                "part's engineering_rationale/part_notes for its load path instead of "
                "adding support here."
            )
        else:
            severity = "warning"
            message = (
                f"Worst overhang {worst_angle:.1f}° exceeds limit "
                f"{overhang_deg}° over {overhang_area:.1f} mm² of faces"
            )
            hint = (
                "Add chamfers or redesign overhanging features; for a horizontal round "
                "hole use blocks.teardrop_bore (peak toward print-up)."
            )
        issues.append(
            {
                "source": "geometry",
                "severity": severity,
                "type": "overhang_exceeded",
                "message": message,
                "hint": hint,
                "overhang_area_mm2": overhang_area,
                "worst_angle_deg": worst_angle,
                "location_xyz_mm": location,
            }
        )

    # Advisory print-pose checks after augura: bed adhesion and sub-layer vertical steps.
    from mesh_io import (
        BRIM_MAX_HEIGHT_RATIO,
        BRIM_MIN_CONTACT_MM2,
        brim_metrics,
        min_horizontal_gap,
    )

    brim = brim_metrics(tm)
    if brim["recommended"]:
        issues.append(
            {
                "source": "geometry",
                "severity": "warning",
                "type": "brim_recommended",
                "message": (
                    f"Bed contact {brim['contact_area_mm2']:.1f} mm2 for a "
                    f"{brim['height_mm']:.1f} mm tall part (height/sqrt(contact) "
                    f"{brim['height_ratio']:.1f}); risk of lifting or tipping"
                ),
                "hint": (
                    f"Print with a brim, or widen the base (contact >= {BRIM_MIN_CONTACT_MM2:g} "
                    f"mm2 and height/sqrt(contact) <= {BRIM_MAX_HEIGHT_RATIO:g} clear this)."
                ),
                "contact_area_mm2": brim["contact_area_mm2"],
                "height_ratio": brim["height_ratio"],
            }
        )
    gap = min_horizontal_gap(tm) if layer_height_mm else None
    if gap and gap[0] < layer_height_mm:
        issues.append(
            {
                "source": "geometry",
                "severity": "warning",
                "type": "vertical_feature_below_layer",
                "message": (
                    f"Horizontal faces at Z {gap[1]:.3f} and {gap[2]:.3f} mm are {gap[0]:.3f} mm "
                    f"apart, under one {layer_height_mm:g} mm layer; the step will be lost or "
                    "rounded to a layer"
                ),
                "hint": "Make the step at least one layer height, or a multiple of it.",
                "min_gap_mm": round(gap[0], 4),
                "layer_height_mm": layer_height_mm,
            }
        )

    issues += _printability_issues(tm, bridge_max_mm, layer_height_mm, limits or {})
    return issues


def _printability_issues(tm, bridge_max_mm: float, layer_height_mm: float | None, limits: dict):
    """Build-volume, floating-region, hole-ceiling, thin-pin and small-text findings (#403)."""
    import mesh_io

    def issue(severity, type_, message, hint, **extra):
        return {
            "source": "geometry",
            "severity": severity,
            "type": type_,
            "message": message,
            "hint": hint,
            **extra,
        }

    out = []
    volume = limits.get("build_volume_mm")
    if volume:
        bv = mesh_io.build_volume_metrics(tm, volume)
        if not bv["fits"]:
            bed = f"{volume['x']:g} x {volume['y']:g} x {volume['z']:g}"
            ext = " x ".join(f"{e:g}" for e in bv["extent_mm"])
            out.append(
                issue(
                    "error",
                    "build_volume_exceeded",
                    f"Part {ext} mm exceeds the {bed} mm build volume on {bv['axis']}, at "
                    f"{bv['location_xyz_mm']}",
                    "Scale it down, reorient it, or split the part.",
                    axis=bv["axis"],
                    extent_mm=bv["extent_mm"],
                    build_volume_mm=volume,
                    location_xyz_mm=bv["location_xyz_mm"],
                )
            )

    fl = mesh_io.floating_regions(tm, layer_height_mm or 0.2)
    if fl["count"]:
        out.append(
            issue(
                "warning",
                "floating_region",
                f"{fl['count']} region(s), {fl['area_mm2']:.1f} mm2, would print on air "
                f"(downward face with nothing beneath), e.g. at {fl['locations_xyz_mm'][0]}",
                "Connect the region to the part below, add a support column, or reorient.",
                region_count=fl["count"],
                area_mm2=fl["area_mm2"],
                locations_xyz_mm=fl["locations_xyz_mm"],
            )
        )

    for c in mesh_io.hole_ceilings(tm)[:1]:
        wide = c["diameter_mm"] > bridge_max_mm
        out.append(
            issue(
                "warning" if wide else "info",
                "hole_ceiling",
                f"Flat ceiling of a {c['diameter_mm']:g} mm blind hole at "
                f"{c['location_xyz_mm']} prints as an unsupported bridge",
                "Make the top a teardrop or chamfer, or add a one-layer sacrificial bridge.",
                diameter_mm=c["diameter_mm"],
                area_mm2=c["area_mm2"],
                location_xyz_mm=c["location_xyz_mm"],
            )
        )

    lw = limits.get("line_width_mm") or limits.get("profile_nozzle_mm")
    if lw:
        pins = mesh_io.thin_pins(tm, lw)
        if pins["count"]:
            out.append(
                issue(
                    "warning",
                    "thin_pin",
                    f"{pins['count']} free-standing pin(s) as thin as {pins['min_width_mm']:g} mm "
                    f"(line width {lw:g} mm), e.g. at {pins['locations_xyz_mm'][0]}",
                    "Thicken pins to two or more line widths; thinner prints perimeters only.",
                    pin_count=pins["count"],
                    min_width_mm=pins["min_width_mm"],
                    line_width_mm=lw,
                    locations_xyz_mm=pins["locations_xyz_mm"],
                )
            )

    nozzle = limits.get("nozzle_mm")
    if nozzle:
        txt = mesh_io.thin_strokes(tm, nozzle)
        if txt["cluster_count"]:
            out.append(
                issue(
                    "warning",
                    "small_text",
                    f"Text strokes as narrow as {txt['min_stroke_mm']:g} mm (nozzle "
                    f"{nozzle:g} mm), e.g. at {txt['locations_xyz_mm'][0]}",
                    "Enlarge the font or stroke width to at least one nozzle diameter.",
                    cluster_count=txt["cluster_count"],
                    min_stroke_mm=txt["min_stroke_mm"],
                    nozzle_mm=nozzle,
                    locations_xyz_mm=txt["locations_xyz_mm"],
                )
            )
    return out


# ---------------------------------------------------------------------------
# Print recipe
# ---------------------------------------------------------------------------


def _layer_height_mm(plan: dict, plan_path: str | None) -> float:
    from units import layer_height_mm

    return layer_height_mm(plan, plan_path)


def _emit_print_recipe(
    plan: dict,
    geometry: dict | None,
    orientation: dict | None = None,
    needs_support: bool = False,
    plan_path: str | None = None,
) -> dict:
    """Build a recommended print recipe from plan constraints + geometry.

    When `orientation` (a print_orientation.py result) is supplied, the recipe's
    `orientation` field carries the computed rotation and its rationale; otherwise
    it falls back to the default flat-bottom-down assumption.

    `needs_support` SHALL be derived from whether the geometry analysis emitted a
    (non-advisory) `overhang_exceeded` finding at the chosen pose, not guessed --
    see documentation/todo-case-history.md#silica-tray-support-claim: this field
    used to be hardcoded `False` regardless of `orientation["support_score"]` or
    any overhang finding, so the delivered recipe always claimed no support was
    needed even when the gate had just flagged one.

    `layer_height_mm` is read from `profile.json`'s optional `motion` block next
    to `plan_path` (same lookup `_run_toolpath_speed_stage` already does -- `motion` is
    never part of BUILD_PLAN.json itself) when declared, falling back to the previous
    `nozzle_mm * 0.5` derivation when no `motion` block is present or `plan_path` is not
    given.
    """
    constraints = plan.get("constraints", {})
    wall_min = constraints.get("wall_min_mm", 1.2)
    nozzle = plan.get("nozzle_mm", 0.4)
    top_bottom_layers = constraints.get("top_bottom_layers", 4)

    layer_height_mm = _layer_height_mm(plan, plan_path)

    # Walls = ceil(wall_min / nozzle), at least 2
    walls = max(2, int((wall_min / nozzle) + 0.999))

    if orientation:
        # Present only when print_orientation.py was run with --speed-model and a
        # candidate matched (see toolpath-speed-advisor); absent otherwise, exactly
        # as before this capability existed.
        speed_fields = (
            {
                "estimated_print_time_s": orientation["total_time_s"],
                "speed_efficiency": orientation["speed_efficiency"],
                "stalled": orientation["stalled"],
            }
            if orientation.get("total_time_s") is not None
            else {}
        )
        orientation_field: dict | str = {
            "rotate": orientation.get("rotate"),
            "strength_score": orientation.get("strength_score"),
            "support_score": orientation.get("support_score"),
            "rationale": orientation.get("rationale"),
            **speed_fields,
        }
    else:
        orientation_field = "flat_bottom_down"

    recipe = {
        "material": plan.get("material", "PLA"),
        "printer": plan.get("printer", ""),
        "nozzle_mm": nozzle,
        "layer_height_mm": layer_height_mm,
        "walls": walls,
        "top_bottom_layers": top_bottom_layers,
        "infill_percent": 20,
        "infill_pattern": "gyroid",
        "supports": needs_support,
        "support_threshold_deg": constraints.get("overhang_max_deg", 45),
        "orientation": orientation_field,
    }
    if geometry:
        recipe["estimated_weight_g"] = geometry.get("weight_g")
        recipe["volume_cm3"] = geometry.get("volume_cm3")

    return recipe


def _run_plan_validation_stage(plan_path: str) -> list[dict]:
    """Validate BUILD_PLAN.json before any plan-consuming stage runs.

    Maps each `plan_validate.validate_plan` error string to a structured `plan_invalid`
    issue. An invalid plan would otherwise crash the kinematic stage (which raw-indexes
    plan fields) with a bare traceback; the gate skips that stage when this returns errors.
    """
    from plan import validate_plan

    return [
        {
            "source": "plan",
            "severity": "error",
            "type": "plan_invalid",
            "message": err,
            "hint": "Fix BUILD_PLAN.json so it passes plan validation (schema + cross-checks).",
        }
        for err in validate_plan(plan_path)
    ]


def _run_telemetry_stage(attempts_log: str) -> list[dict]:
    """Warn when the per-attempt telemetry log is absent, empty, or unparseable
    (advisory only -- geometry is unaffected either way).

    Folds by (part_id, attempt) first, so a base record plus its visual-review
    follow-up for the same attempt is not mistaken for two records when only one
    of them would parse (both parse here, but the fold keeps this consistent
    with every other consumer of attempts.jsonl).
    """
    from log import fold_attempts
    from units import make_issue

    if os.path.isfile(attempts_log):
        records = []
        with open(attempts_log, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        if fold_attempts(records):
            return []

    return [
        make_issue(
            "telemetry",
            "warning",
            "telemetry_missing",
            f"No attempt telemetry found at {attempts_log}.",
            "Attempts are logged by the telemetry.py PostToolUse hook (see init_permissions.py).",
        )
    ]


def _run_parameters_presence_stage(project_root: str) -> list[dict]:
    """Warn when Phase 1's dimension checkpoint recorded that real-world sourcing
    happened (a `phase1/dimensions_approved: parameters.py written` line in
    build/journal.md) but parameters.py is missing or empty at the project root
    (advisory only -- geometry is unaffected either way)."""
    from units import make_issue

    journal_path = os.path.join(project_root, "build", "journal.md")
    if not os.path.isfile(journal_path):
        return []

    with open(journal_path, encoding="utf-8") as f:
        sourced = any(
            line.startswith("- phase1/dimensions_approved: parameters.py written") for line in f
        )
    if not sourced:
        return []

    params_path = os.path.join(project_root, "parameters.py")
    if os.path.isfile(params_path) and os.path.getsize(params_path) > 0:
        return []

    return [
        make_issue(
            "parameters",
            "warning",
            "parameters_missing",
            f"No sourced-measurement provenance found at {params_path}.",
            "Write parameters.py per the parameters.py section of skill/phase1_requirements.md.",
        )
    ]


def _run_parameters_unresolved_stage(project_root: str) -> list[dict]:
    """Warn when parameters.py assigns the `-1` unresolved-dimension placeholder.

    parameters.py records the Phase 1 dimension table verbatim; a `-1` there means a
    `missing` row was approved despite the exit gate forbidding it. Advisory only --
    the geometry was built from some concrete value regardless.
    """
    import ast

    from units import make_issue

    params_path = os.path.join(project_root, "parameters.py")
    if not os.path.isfile(params_path):
        return []

    try:
        with open(params_path, encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=params_path)
    except SyntaxError:
        return []

    def _is_neg_one(node: ast.expr) -> bool:
        return (
            isinstance(node, ast.UnaryOp)
            and isinstance(node.op, ast.USub)
            and isinstance(node.operand, ast.Constant)
            and node.operand.value == 1
        )

    issues = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and _is_neg_one(node.value):
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            for name in names:
                issues.append(
                    make_issue(
                        "parameters",
                        "warning",
                        "parameters_unresolved",
                        f"parameters.py assigns the -1 unresolved-dimension placeholder to {name}.",
                        "Resolve the dimension to a sourced value or record it as `assumed` "
                        "with a concrete value (skill/phase1_requirements.md exit checkpoint).",
                    )
                )
    return issues


_ORIGIN_TAGS = ("user", "researched", "assumed", "design choice")
_MUTABILITY_SUFFIX = re.compile(r",\s*(?:range\s+\S+|free|fixed)\s*$", re.IGNORECASE)


def _origin_issues(name: str, value: float, comment: str) -> list[dict]:
    """Advisories on one constant's `<origin>: <how>` comment."""
    from units import make_issue

    comment = comment.strip()
    tag = next((t for t in _ORIGIN_TAGS if comment.lower().startswith(t)), None)
    how = _MUTABILITY_SUFFIX.sub("", comment).partition(":")[2].strip()
    if tag == "assumed":
        return [
            make_issue(
                "parameters",
                "warning",
                "parameter_assumed",
                f"parameters.py {name} = {value:g} is a guess: {how or 'no basis stated'}.",
                "Measure it, then change the line to # user: <how you measured it>.",
            )
        ]
    if tag in ("user", "researched") and not how:
        return [
            make_issue(
                "parameters",
                "warning",
                "parameter_source_missing",
                f"parameters.py {name} is tagged '{tag}' but does not say how it was obtained.",
                f"Write # {tag}: <how or source> (skill/phase1_requirements.md).",
            )
        ]
    return []


def _run_parameters_traceability_stage(project_root: str, plan: dict) -> list[dict]:
    """Advisory: a parameters.py constant without an origin tag comment, and a numeric
    instance param in the plan that duplicates a constant's value instead of
    referencing it (a hand-copied number goes stale when the constant is edited)."""
    import ast

    import plan_params
    from units import make_issue

    params_path = os.path.join(project_root, "parameters.py")
    if not os.path.isfile(params_path):
        return []
    with open(params_path, encoding="utf-8") as f:
        source = f.read()
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    lines = source.splitlines()
    consts = plan_params.load_constants(Path(params_path))
    issues = []
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1):
            continue
        name = getattr(node.targets[0], "id", None)
        if name not in consts:
            continue
        comment = lines[node.lineno - 1].partition("#")[2]
        issues.extend(_origin_issues(name, consts[name], comment))
        if not any(tag in comment.lower() for tag in _ORIGIN_TAGS):
            issues.append(
                make_issue(
                    "parameters",
                    "warning",
                    "parameters_untagged",
                    f"parameters.py constant {name} has no origin tag comment.",
                    "End the line with # user, # researched: <source>, # assumed or "
                    "# design choice (skill/phase1_requirements.md).",
                )
            )
    by_value: dict[float, str] = {}
    for name, value in consts.items():
        by_value.setdefault(value, name)
    for part in plan.get("parts", []):
        for block in part.get("blocks_needed", []):
            if not isinstance(block, dict):
                continue
            for pname, value in (block.get("params") or {}).items():
                if isinstance(value, (int, float)) and value not in (0, 1) and value in by_value:
                    issues.append(
                        make_issue(
                            "parameters",
                            "warning",
                            "parameter_literal_duplicates_constant",
                            f"Part '{part.get('id')}' instance '{block.get('id')}' param "
                            f"'{pname}' = {value} equals parameters.py {by_value[value]}.",
                            f'Use the expression "{by_value[value]}" so an edit to the '
                            "constant reaches the build.",
                        )
                    )
    return issues


def _run_kinematic_stage(plan: dict, stl_dir: str | None, parts_dir: str | None) -> list[dict]:
    """Run the kinematic range check when the plan declares any joints.

    Reads the separate part STLs the model export wrote; one part script cannot
    regenerate the STLs a joint sweep compares.
    """
    if not plan.get("kinematics"):
        return []
    from kinematic_check import run_kinematic_check

    return run_kinematic_check(plan, stl_dir or ".", parts_dir=parts_dir)


def _run_stl_dir_stage(
    check_fn: Callable[..., list[dict]], plan: dict, stl_dir: str | None, parts_dir: str | None
) -> list[dict]:
    """Shared call shape for a whole-model check stage that takes `(plan, stl_dir,
    parts_dir=...)`, defaulting `stl_dir` to the current directory."""
    return check_fn(plan, stl_dir or ".", parts_dir=parts_dir)


def _run_plate_clearance_stage(
    plan: dict, stl_dir: str | None, parts_dir: str | None, plan_path: str
) -> list[dict]:
    """Check co-plated unions keep a gap above one layer height.

    No-op unless some plate holds more than one union; the check reads the
    separate per-union STLs the model export wrote.
    """
    from plate_clearance_check import run_plate_clearance_check

    return run_plate_clearance_check(plan, stl_dir or ".", parts_dir=parts_dir, plan_path=plan_path)


def _run_keep_out_stage(plan: dict, stl_dir: str | None, parts_dir: str | None) -> list[dict]:
    """Check every declared keep-out zone against every foreign union.
    No-op unless the model export produced at least one zone STL.
    """
    from keep_out_check import run_keep_out_check

    return _run_stl_dir_stage(run_keep_out_check, plan, stl_dir, parts_dir)


def _run_assembly_interference_stage(
    plan: dict, stl_dir: str | None, parts_dir: str | None, prior_issues: list[dict]
) -> list[dict]:
    """Check every pair of unions for rest-pose overlap.

    This stage covers every union, so it re-reports a stale union an earlier whole-model
    stage already flagged as `stale_artifact`; those duplicates are dropped here.
    """
    from assembly_interference_check import run_assembly_interference_check

    already_stale = {
        i.get("union") for i in prior_issues if i.get("type") == "stale_artifact" and i.get("union")
    }
    issues = _run_stl_dir_stage(run_assembly_interference_check, plan, stl_dir, parts_dir)
    return [
        i
        for i in issues
        if not (i.get("type") == "stale_artifact" and i.get("union") in already_stale)
    ]


def _read_orientations(script_path: str, orientation: dict | None) -> dict:
    """Per-union print orientations for the edge-treatment rule (classified in print pose).

    Reads `orientations.json` next to the script (the pipeline's `build/orientations.json`,
    keyed by union id) and falls back to the single `--orientation` result for this part's
    own union when that file is absent.
    """
    orientations: dict = {}
    orientations_path = os.path.join(
        os.path.dirname(os.path.abspath(script_path)), "orientations.json"
    )
    if os.path.isfile(orientations_path):
        from units import read_json

        orientations = read_json(orientations_path, "orientations.json")
    stem = os.path.splitext(os.path.basename(script_path))[0]
    if orientation and stem not in orientations:
        orientations[stem] = orientation
    return orientations


def _run_hooked_stages(
    plan: dict, script_path: str, orientation: dict | None
) -> tuple[list[dict], list[dict]]:
    """Edge-treatment and feature-presence findings from one script execution.

    Their hooks patch disjoint CadQuery methods (fillet/chamfer vs cut/union), so the
    feature check runs nested inside the edge check's load. Feature-presence asserts in the
    build pose, so a part with a non-identity print rotate keeps its own load.
    """
    from edge_treatment_check import run_edge_treatment_check
    from exporters import _load_result
    from feature_presence_check import run_feature_presence_check

    orientations = _read_orientations(script_path, orientation)
    stem = os.path.splitext(os.path.basename(script_path))[0]
    rotate = (orientations.get(stem) or {}).get("rotate")
    if rotate:
        return (
            run_edge_treatment_check(plan, script_path, orientations),
            run_feature_presence_check(plan, script_path),
        )

    box: dict = {}

    def authored_load() -> Any:
        box["result"] = _load_result(script_path, None, fresh=True)
        return box["result"]

    def edge_load() -> Any:
        box["feature"] = run_feature_presence_check(plan, script_path, authored_load)
        return box["result"] if "result" in box else authored_load()

    edge = run_edge_treatment_check(plan, script_path, orientations, edge_load)
    feature = box.get("feature")
    if feature is None:  # edge check returned before loading (no matching part)
        feature = run_feature_presence_check(plan, script_path)
    return edge, feature


def _run_oracle_stage(
    plan: dict,
    plan_path: str,
    script_path: str,
    feature_issues: list[dict],
    stl_dir: str | None = None,
) -> list[dict]:
    """`oracle_unmet` findings for the part's bound acceptance statements (build pose;
    sectioned extents on the assembled STLs in `stl_dir`)."""
    import oracle
    import plan_params

    doc = oracle.load(oracle.acceptance_for(plan_path))
    if doc is None:
        return []
    stem = os.path.splitext(os.path.basename(script_path))[0]
    part = next((p for p in plan.get("parts", []) if p.get("id") == stem), None)
    if part is None:
        return []
    consts = plan_params.load_constants(oracle.acceptance_for(plan_path).parent / "parameters.py")
    kinds = {s["id"]: s["kind"] for s in doc.get("statements", [])}
    needs_body = any(
        b["part"] == stem
        and kinds.get(b["statement"]) in ("extent", "probe")
        and not b.get("sections")
        for b in plan.get("acceptance_bindings") or []
    )
    body = _load_part_body(part, script_path) if needs_body else None
    issues = oracle.verify(plan, doc, stem, body, feature_issues, consts)
    return issues + oracle.verify_assembled(plan, doc, stem, stl_dir or ".", consts)


def _load_part_body(part: dict, script_path: str):
    """The part's finished build-pose body: every union's solids as one compound."""
    import cadquery as cq

    from exporters import _load_result
    from units import resolve_unions

    unions = resolve_unions(part, _load_result(script_path))
    return cq.Compound.makeCompound([v for _, wp in unions for v in wp.vals()])


def _run_plan_probes_stage(plan: dict, script_path: str) -> list[dict]:
    """`probe_unmet` errors for the part's authored `probes[]` on its finished body.

    Labels bound to an acceptance statement are skipped: the oracle stage owns them.
    """
    import probes as probes_mod

    stem = os.path.splitext(os.path.basename(script_path))[0]
    part = next((p for p in plan.get("parts", []) if p.get("id") == stem), None)
    bound = {
        label
        for b in plan.get("acceptance_bindings") or []
        if b.get("part") == stem
        for label in b.get("probes") or []
    }
    entries = [e for e in (part or {}).get("probes") or [] if e.get("label") not in bound]
    if part is None or not entries:
        return []
    body = _load_part_body(part, script_path)
    # plan_probes on a probes-only part yields just the authored entries (lists as tuples)
    authored, _ = probes_mod.plan_probes({"probes": entries})
    issues = []
    for probe in authored:
        ok, got = probes_mod.evaluate(probe, body)
        if ok:
            continue
        expected = probes_mod.as_dict(probe)
        issues.append(
            {
                "source": "geometry",
                "severity": "error",
                "type": "probe_unmet",
                "label": probe.label,
                "kind": probe.kind,
                "expected": expected,
                "observed": got,
                "message": f"probe {probe.label!r} ({probe.kind}) failed: observed {got}",
                "hint": (
                    "The built solid disagrees with the drawing at this point. Re-read the "
                    "view the label cites: which side of the dimension the material lies "
                    "on, bend radius side, flange direction."
                ),
            }
        )
    return issues


def _run_toolpath_speed_stage(
    plan: dict, plan_path: str, script_path: str, stl_dir: str
) -> list[dict]:
    """Corner/crowding print-time advisory findings, in print pose
    (always advisory).

    Reads `motion` from `profile.json` next to the plan; a missing block is a
    stated skip, not an error. Passes the union's posed STL (from `stl_dir`, the
    assembled-pose STL every whole-model stage reads) so the layer-time/stall model can
    run alongside the corner model; a missing STL still yields the authored-corner-only
    findings.
    """
    from toolpath_speed import run_toolpath_speed_check
    from units import resolve_unions

    profile_path = os.path.join(os.path.dirname(os.path.abspath(plan_path)), "profile.json")
    motion = None
    if os.path.isfile(profile_path):
        from units import read_json

        motion = read_json(profile_path, "profile.json").get("motion")
    if not motion:
        return []

    stem = os.path.splitext(os.path.basename(script_path))[0]
    part = next((p for p in plan.get("parts", []) if p.get("id") == stem), None)
    stl_for_union: str | None = None
    if part is not None:
        try:
            from exporters import _load_result

            script_result = _load_result(script_path)
            unions = resolve_unions(part, script_result)
            if len(unions) == 1:
                stl_for_union = os.path.join(stl_dir, f"{unions[0][0]}.stl")
        except Exception as exc:
            print(
                f"toolpath-speed stage: could not resolve STL for {stem}: {exc}",
                file=sys.stderr,
            )
            stl_for_union = None

    check_result = run_toolpath_speed_check(plan, script_path, motion, stl_for_union)
    if check_result.get("status") != "ok":
        return []
    return check_result.get("issues", [])


def _is_hinge_associated_union(plan: dict, union_id: str) -> bool:
    """True when `union_id` is the moving_union of a revolute kinematics entry, or is
    the union of a `pin_hinge` joints entry's member (see hinge-guard-lint spec)."""
    from units import iter_kinematics_entries, member_union

    for entry in iter_kinematics_entries(plan.get("kinematics", [])):
        if entry.get("type") == "revolute" and entry.get("moving_union") == union_id:
            return True
    parts_by_id = {p["id"]: p for p in plan.get("parts", [])}
    for joint in plan.get("joints", []):
        if joint.get("block") != "pin_hinge":
            continue
        for m in joint.get("members", []):
            part = parts_by_id.get(m.get("part"))
            if part is not None and member_union(part, m) == union_id:
                return True
    return False


def _run_hinge_guard_stage(plan: dict, script_path: str) -> list[dict]:
    """Flag a hinge-associated union whose script builds a boolean union but never calls
    `verify_seated`/`verify_backed`/`pin_hinge` (advisory).

    Makes a pre-existing, hand-rolled revolute-hinge script's missing guard visible even
    though it was never re-authored under the guard's own rule (see hinge-guard-lint spec).
    """
    from units import iter_unions, make_issue

    stem = os.path.splitext(os.path.basename(script_path))[0]
    part = next((p for p in plan.get("parts", []) if p.get("id") == stem), None)
    if part is None:
        return []

    hinge_unions = sorted(
        uid
        for p, uid, _plate in iter_unions(plan)
        if p is part and _is_hinge_associated_union(plan, uid)
    )
    if not hinge_unions:
        return []

    try:
        with open(script_path, encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=script_path)
    except (OSError, SyntaxError):
        return []

    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    has_union_call = any(
        isinstance(c.func, ast.Attribute) and c.func.attr == "union" for c in calls
    )
    if not has_union_call:
        return []

    has_guard_call = any(
        (isinstance(c.func, ast.Name) and c.func.id in _HINGE_GUARD_CALL_NAMES)
        or (isinstance(c.func, ast.Attribute) and c.func.attr in _HINGE_GUARD_CALL_NAMES)
        for c in calls
    )
    if has_guard_call:
        return []

    return [
        make_issue(
            "hinge_guard",
            "warning",
            "hinge_guard_missing",
            f"Union(s) {', '.join(hinge_unions)} are hinge-associated (a revolute "
            "kinematics moving_union or a pin_hinge joints member) but the script has "
            "no call to verify_seated, verify_backed, or pin_hinge.",
            "Guard the hinge seating with cq_verify.verify_seated/verify_backed, or "
            "build the joint via blocks.joints.pin_hinge, per prompts/part.md rule 8.",
            unions=hinge_unions,
        )
    ]


def _run_gridfinity_stage(script_path: str) -> list[dict]:
    """Check Gridfinity conformance for a part built on the Gridfinity blocks.

    Auto-scoped: no-op unless the part script actually reaches for a Gridfinity block, so
    ordinary parts never pay for it and a Gridfinity part cannot silently skip it. Grid,
    height, foot-profile, and mating findings are blocking -- a part that misses the
    standard does not fit anything, which no amount of print tuning fixes.
    """
    try:
        with open(script_path, encoding="utf-8") as f:
            source = f.read()
    except OSError:
        return []
    if "gridfinity" not in source:
        return []

    from gridfinity_check import run_gridfinity_check

    issues, _ = run_gridfinity_check(script_path)
    return issues


def _run_cosmetic_slope_stage(plan: dict, script_path: str, orientation: dict | None) -> list[dict]:
    """Report up-facing cosmetic stair-step area for a visual_quality part (advisory).

    Surfaces the up-facing gentle-incline area the print-orientation step measured at the
    chosen pose (`cosmetic_slope_area_mm2` in the `--orientation` result). No-op unless the
    part's effective `optimize_for` is `visual_quality`; degrades to `check_skipped` when
    the orientation result (or that field) is unavailable, since the metric is only
    meaningful in the chosen print pose -- never measured in the build pose.
    """
    from units import make_issue

    stem = os.path.splitext(os.path.basename(script_path))[0]
    part = next((p for p in plan.get("parts", []) if p.get("id") == stem), None)
    if part is None:
        return []
    effective = part.get("optimize_for") or plan.get("optimize_for", "strength")
    if effective != "visual_quality":
        return []

    if not orientation or "cosmetic_slope_area_mm2" not in orientation:
        return [
            make_issue(
                "cosmetic_slope",
                "warning",
                "check_skipped",
                "No print orientation available; cannot measure cosmetic slope area in the "
                "print pose.",
                "Pass --orientation (the part's print_orientation result) so the "
                "cosmetic-slope check can run.",
            )
        ]

    area = orientation["cosmetic_slope_area_mm2"]
    if area <= COSMETIC_SLOPE_MIN_AREA_MM2:
        return []
    return [
        make_issue(
            "cosmetic_slope",
            "warning",
            "cosmetic_slope",
            f"{area:.1f} mm2 of up-facing surface sits in the 5-45 deg stair-step band at the "
            "chosen print orientation -- visible layer stepping on a visual_quality part.",
            "Reshape the shallow slope to >= 45 deg or vertical, chamfer-step it, or lower "
            "layer height for the 20-45 deg range (see the FDM 'Cosmetic Slopes' guideline). "
            "The optimizer already picked the least-stepping orientation, so rotation alone "
            "will not remove it.",
            area_mm2=area,
        )
    ]


def _run_parameter_routing_stage(plan: dict, script_path: str) -> list[dict]:
    """Flag a part script edited outside the newest parameter-entry baseline's targets (advisory).

    `log.py request add --snapshot-scripts` records each part script's hash on a
    `parameter`-level entry. A script whose hash has since changed, whose part is not in
    the entry's `targets`, and that no `joints` entry links to a targeted part, was edited
    by hand instead of being routed through `joints`/`mate_chain.py`.
    """
    from freshness import script_hash
    from units import make_issue

    entry = max(
        (e for e in plan.get("request_log") or [] if e.get("script_baseline")),
        key=lambda e: e["ts"],
        default=None,
    )
    if entry is None:
        return []
    targeted = {t.split(".")[0] for t in entry.get("targets") or []}
    exempt = set(targeted)
    for joint in plan.get("joints") or []:
        members = {m["part"] for m in joint["members"]}
        if members & targeted:
            exempt |= members
    build_dir = os.path.dirname(os.path.abspath(script_path))
    issues = []
    for part_id, baseline in sorted(entry["script_baseline"].items()):
        path = os.path.join(build_dir, f"{part_id}.py")
        if part_id in exempt or not os.path.isfile(path) or script_hash(path) == baseline:
            continue
        issues.append(
            make_issue(
                "request_log",
                "warning",
                "routing_violation",
                f"{part_id}.py changed since the parameter-level request {entry['text']!r} "
                f"(targets: {', '.join(sorted(targeted)) or 'none'}), but {part_id} is neither "
                "targeted nor joint-linked to a target.",
                "Revert the edit and route the shared value through `joints`/`mate_chain.py` "
                "(a derived pose or shared block parameter), or, if the change is intended, "
                "add the part to the entry's targets.",
                part_id=part_id,
            )
        )
    return issues


def _analyze_3mf(model_3mf_path: str) -> list[dict]:
    """Check a 3MF deliverable for non-manifold edges as a slicer reads it.

    Loads the mesh without vertex welding (process=False) so unwelded
    tessellation seams surface here instead of being silently auto-repaired the
    way the STL/trimesh path does. An STL cannot use this check (it stores no
    shared vertices), so it is 3MF-only.
    """
    try:
        from exporters.threemf_multi import count_nonmanifold_edges
    except ImportError as exc:
        return [
            {
                "source": "geometry",
                "severity": "warning",
                "type": "check_skipped",
                "message": f"trimesh not available for 3MF manifold check: {exc}",
                "hint": "pip install trimesh numpy",
            }
        ]

    nonmanifold = count_nonmanifold_edges(model_3mf_path)
    if nonmanifold:
        return [
            {
                "source": "geometry",
                "severity": "error",
                "type": "non_manifold_edge",
                "message": (
                    f"3MF has {nonmanifold} non-manifold edges by vertex index "
                    "(a slicer will reject or repair it)"
                ),
                "hint": "Weld coincident tessellation vertices before writing the 3MF.",
            }
        ]
    return []


def _run_wrapper_and_geometry(
    script_path: str,
    plan: dict,
    plan_path: str,
    stl_path: str | None,
    orientation: dict | None,
) -> tuple[list[dict], Any]:
    """Wrapper DFM + per-union geometry/overhang findings, and the wrapper's geometry block.

    The only gate step that executes the part script through the wrapper and analyzes the
    exported STLs; every later stage works on its findings, the plan or the assembly files.
    """
    overhang_deg = plan.get("constraints", {}).get("overhang_max_deg", 45)
    bridge_max_mm = plan.get("constraints", {}).get("bridge_max_mm", 10.0)
    layer_height = _layer_height_mm(plan, plan_path)
    from units import printer_limits, union_entries

    limits = printer_limits(plan, plan_path)
    cad = plan.get("design_intent") == "cad"
    fin_hints = plan.get("constraints", {}).get("fin_hints", True) and not cad
    sacrificial = {u for u, e in union_entries(plan).items() if e.get("sacrificial")}

    # ---- wrapper DFM ----
    wrapper_issues, discovered_stl, geometry, discovered_stls = _run_wrapper_check(
        script_path, plan
    )

    # An explicit `stl_path` override names one specific STL to analyze. Otherwise
    # analyze every union STL the wrapper produced -- a multi-union part's `stl`
    # (== stls[0]) would silently skip the geometry/overhang check for every other
    # union.
    effective_stls = (
        [stl_path]
        if stl_path
        else (discovered_stls or ([discovered_stl] if discovered_stl else []))
    )
    effective_stls = [p for p in effective_stls if p and os.path.exists(p)]

    # ---- geometry + overhang ----
    if effective_stls:
        stem = os.path.splitext(os.path.basename(script_path))[0]
        part = next((p for p in plan.get("parts", []) if p.get("id") == stem), None)
        multi = len(effective_stls) > 1
        # Each union prints in its own pose: a multi-union part takes every union's
        # rotate from orientations.json; --orientation alone can't say which union it is.
        orients = _read_orientations(script_path, None) if multi else {}
        geo_issues = []
        fin_stls: list[str] = []
        for stl in effective_stls:
            uid = os.path.splitext(os.path.basename(stl))[0]
            if uid in sacrificial:
                fin_stls.append(stl)
                continue
            rotate = ((orients.get(uid) if multi else orientation) or {}).get("rotate")
            clearance_zones = _clearance_opening_zones(plan, part, rotate) if part else []
            stl_issues = _analyze_stl(
                stl, overhang_deg, rotate, clearance_zones, bridge_max_mm, layer_height, limits
            )
            if fin_hints and any(
                i["type"] == "overhang_exceeded" and i["severity"] == "warning" for i in stl_issues
            ):
                stl_issues += _fin_hint_issues(stl, overhang_deg, rotate, bridge_max_mm)
            if multi:
                stl_issues = [
                    {**i, "union": uid, "message": f"[{uid}] {i['message']}"} for i in stl_issues
                ]
            geo_issues.extend(stl_issues)
        if fin_stls:
            geo_issues.append(_designed_support_issue(fin_stls))
        approved = _approved_b1(plan_path).get(stem)
        geo_issues += _through_hole_issues(
            part, [s for s in effective_stls if s not in fin_stls], approved, cad
        )
    else:
        geo_issues = [
            {
                "source": "geometry",
                "severity": "warning",
                "type": "check_skipped",
                "message": "No STL available for geometry analysis",
                "hint": "Run with --stl <path> or ensure wrapper produces an STL.",
            }
        ]

    wrapper_issues = [i for i in wrapper_issues if i.get("union") not in sacrificial]
    issues = wrapper_issues + geo_issues
    if cad:
        issues = [i for i in issues if i["type"] not in PRINT_ONLY_TYPES]
    return issues, geometry


# ---------------------------------------------------------------------------
# Stage registry
#
# Every check after the wrapper/geometry step is one `Stage`: a name, a function
# `(GateContext) -> list[finding]` and the conditions under which it runs. `run_gate`
# only walks `GATE_STAGES` in order and appends each stage's findings, so adding a check
# is one registry entry and the order of the report's `issues` is the order of the table.
# The `_run_*_stage` functions below stay the stage bodies (and the unit-test surface);
# the `_stage_*` adapters only map the context onto their arguments.
# ---------------------------------------------------------------------------


@dataclass
class GateContext:
    """Inputs and shared state of one gate run, handed to every registered stage."""

    script_path: str
    plan_path: str
    plan: dict
    orientation: dict | None
    stl_dir: str
    attempts_log: str
    model_3mf_path: str | None
    cad: bool
    # Findings emitted so far (wrapper/geometry first, then each stage in table order).
    issues: list[dict] = field(default_factory=list)
    # Set by the `plan_validation` stage; stages with `needs_valid_plan` read it.
    plan_valid: bool = False
    # Hand-off between stages that share an expensive step (see `_stage_edge_treatment`).
    shared: dict[str, Any] = field(default_factory=dict)

    @property
    def project_root(self) -> str:
        return os.path.dirname(os.path.abspath(self.plan_path))

    @property
    def parts_dir(self) -> str:
        # Every part script lives alongside script_path, so that directory doubles as
        # parts_dir for the freshness check the whole-model stages run.
        return os.path.dirname(os.path.abspath(self.script_path))


@dataclass(frozen=True)
class Stage:
    name: str
    run: Callable[[GateContext], list[dict]]
    # Skipped (no findings) until the plan validated: these raw-index plan fields, so a
    # malformed plan must fail on the structured `plan_invalid` error instead of crashing.
    needs_valid_plan: bool = False
    # Printability-only check: skipped when the plan's design_intent is "cad".
    print_only: bool = False


def _stage_3mf(ctx: GateContext) -> list[dict]:
    # 3MF deliverable manifold check (index topology, as a slicer reads it)
    if ctx.model_3mf_path and os.path.exists(ctx.model_3mf_path):
        return _analyze_3mf(ctx.model_3mf_path)
    return []


def _stage_telemetry(ctx: GateContext) -> list[dict]:
    # Runs unconditionally -- even a malformed plan is exactly when telemetry matters.
    return _run_telemetry_stage(ctx.attempts_log)


def _stage_parameters_presence(ctx: GateContext) -> list[dict]:
    return _run_parameters_presence_stage(ctx.project_root)


def _stage_parameters_unresolved(ctx: GateContext) -> list[dict]:
    return _run_parameters_unresolved_stage(ctx.project_root)


def _stage_plan_validation(ctx: GateContext) -> list[dict]:
    # The wrapper/geometry step reads the plan only through defaulted .get lookups, so it is
    # safe on a malformed plan; the stages marked `needs_valid_plan` are not.
    issues = _run_plan_validation_stage(ctx.plan_path)
    ctx.plan_valid = not any(i["severity"] == "error" for i in issues)
    return issues


def _stage_parameters_traceability(ctx: GateContext) -> list[dict]:
    return _run_parameters_traceability_stage(ctx.project_root, ctx.plan)


def _stage_kinematic(ctx: GateContext) -> list[dict]:
    return _run_kinematic_stage(ctx.plan, ctx.stl_dir, ctx.parts_dir)


def _stage_plate_clearance(ctx: GateContext) -> list[dict]:
    return _run_plate_clearance_stage(ctx.plan, ctx.stl_dir, ctx.parts_dir, ctx.plan_path)


def _stage_keep_out(ctx: GateContext) -> list[dict]:
    return _run_keep_out_stage(ctx.plan, ctx.stl_dir, ctx.parts_dir)


def _stage_assembly_interference(ctx: GateContext) -> list[dict]:
    # Reads the findings so far (it skips pairs the earlier whole-model stages already flagged).
    return _run_assembly_interference_stage(ctx.plan, ctx.stl_dir, ctx.parts_dir, ctx.issues)


def _stage_edge_treatment(ctx: GateContext) -> list[dict]:
    # Edge-treatment (chamfer/fillet) and feature-presence (declared interfaces built) come
    # from one shared script execution; this stage reports the first and parks the second
    # for `_stage_feature_presence` and the oracle stage.
    edge_issues, feature_issues = _run_hooked_stages(ctx.plan, ctx.script_path, ctx.orientation)
    ctx.shared["feature_issues"] = feature_issues
    return edge_issues


def _stage_toolpath_speed(ctx: GateContext) -> list[dict]:
    return _run_toolpath_speed_stage(ctx.plan, ctx.plan_path, ctx.script_path, ctx.stl_dir)


def _stage_feature_presence(ctx: GateContext) -> list[dict]:
    return ctx.shared["feature_issues"]


def _stage_oracle(ctx: GateContext) -> list[dict]:
    # Acceptance statements (only when acceptance.json exists).
    return _run_oracle_stage(
        ctx.plan, ctx.plan_path, ctx.script_path, ctx.shared["feature_issues"], ctx.stl_dir
    )


def _stage_plan_probes(ctx: GateContext) -> list[dict]:
    # Authored plan probes on the finished body (drawing profile; plain scripts too).
    return _run_plan_probes_stage(ctx.plan, ctx.script_path)


def _stage_hinge_guard(ctx: GateContext) -> list[dict]:
    return _run_hinge_guard_stage(ctx.plan, ctx.script_path)


def _stage_cosmetic_slope(ctx: GateContext) -> list[dict]:
    return _run_cosmetic_slope_stage(ctx.plan, ctx.script_path, ctx.orientation)


def _stage_gridfinity(ctx: GateContext) -> list[dict]:
    return _run_gridfinity_stage(ctx.script_path)


def _stage_parameter_routing(ctx: GateContext) -> list[dict]:
    return _run_parameter_routing_stage(ctx.plan, ctx.script_path)


# Order is the order of findings in the report. `edge_treatment` must precede
# `feature_presence` and `oracle` (they read what it parks in `ctx.shared`), and
# `plan_validation` must precede every `needs_valid_plan` stage.
GATE_STAGES: tuple[Stage, ...] = (
    Stage("3mf_manifold", _stage_3mf),
    Stage("telemetry", _stage_telemetry),
    Stage("parameters_presence", _stage_parameters_presence),
    Stage("parameters_unresolved", _stage_parameters_unresolved),
    Stage("plan_validation", _stage_plan_validation),
    Stage("parameters_traceability", _stage_parameters_traceability, needs_valid_plan=True),
    Stage("kinematic", _stage_kinematic, needs_valid_plan=True),
    Stage("plate_clearance", _stage_plate_clearance, needs_valid_plan=True, print_only=True),
    Stage("keep_out", _stage_keep_out, needs_valid_plan=True),
    Stage("assembly_interference", _stage_assembly_interference, needs_valid_plan=True),
    Stage("edge_treatment", _stage_edge_treatment, needs_valid_plan=True),
    Stage("toolpath_speed", _stage_toolpath_speed, needs_valid_plan=True, print_only=True),
    Stage("feature_presence", _stage_feature_presence, needs_valid_plan=True),
    Stage("oracle", _stage_oracle, needs_valid_plan=True),
    Stage("plan_probes", _stage_plan_probes, needs_valid_plan=True),
    Stage("hinge_guard", _stage_hinge_guard, needs_valid_plan=True),
    Stage("cosmetic_slope", _stage_cosmetic_slope, needs_valid_plan=True, print_only=True),
    Stage("gridfinity", _stage_gridfinity, needs_valid_plan=True),
    Stage("parameter_routing", _stage_parameter_routing, needs_valid_plan=True),
)


def run_gate(
    script_path: str,
    plan_path: str,
    stl_path: str | None = None,
    stl_dir: str | None = None,
    model_3mf_path: str | None = None,
    orientation: dict | None = None,
    attempts_log: str | None = None,
) -> dict:
    """
    Run all quality checks against script_path.

    Returns a report dict:
        {
            "passed": bool,
            "issues": [...],
            "print_recipe": {...} | null,
        }
    """
    from units import read_json

    plan = read_json(plan_path, "BUILD_PLAN.json")
    script_dir = os.path.dirname(os.path.abspath(script_path))
    ctx = GateContext(
        script_path=script_path,
        plan_path=plan_path,
        plan=plan,
        orientation=orientation,
        stl_dir=stl_dir if stl_dir is not None else script_dir,
        attempts_log=attempts_log or os.path.join(script_dir, "attempts.jsonl"),
        model_3mf_path=model_3mf_path,
        cad=plan.get("design_intent") == "cad",
    )
    ctx.issues, geometry = _run_wrapper_and_geometry(
        script_path, plan, plan_path, stl_path, orientation
    )

    for stage in GATE_STAGES:
        if (stage.print_only and ctx.cad) or (stage.needs_valid_plan and not ctx.plan_valid):
            continue
        ctx.issues += stage.run(ctx)

    all_issues = ctx.issues
    for issue in all_issues:
        issue["action"] = _classify_action(issue)
    errors = [i for i in all_issues if i["severity"] == "error"]
    passed = not errors
    needs_support = any(
        i["type"] == "overhang_exceeded" and i["severity"] == "warning" for i in all_issues
    )

    return {
        "passed": passed,
        "issues": all_issues,
        "print_recipe": (
            _emit_print_recipe(plan, geometry, orientation, needs_support, plan_path)
            if passed
            else None
        ),
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _blocking_ids(report: dict) -> set[tuple]:
    return {
        (i.get("type"), i.get("union"), i.get("source"))
        for i in report.get("issues", [])
        if i.get("action") in ("fix", "re_export")
    }


def gate_delta(previous: dict, current: dict) -> dict:
    """Blocking findings (type, union, source) resolved and regressed since previous."""
    before, after = _blocking_ids(previous), _blocking_ids(current)

    def listed(ids):
        return [{"type": t, "union": u, "source": src} for t, u, src in sorted(ids, key=str)]

    return {"resolved": listed(before - after), "regressed": listed(after - before)}


def main():
    parser = argparse.ArgumentParser(description="Run quality gate on a CAD model script")
    parser.add_argument("--script", required=True, help="Path to the part/union Python script")
    parser.add_argument("--plan", required=True, help="Path to BUILD_PLAN.json")
    parser.add_argument("--stl", default=None, help="Pre-exported STL path (optional)")
    parser.add_argument(
        "--model-3mf",
        default=None,
        help="3MF deliverable to check for non-manifold edges (optional)",
    )
    parser.add_argument(
        "--stl-dir",
        default=None,
        help="Directory holding every union's assembled STL for the kinematic/plate-"
        "clearance sweep (default: alongside --script). Pass this when STLs live in a "
        "separate stl/ directory rather than next to the part scripts.",
    )
    parser.add_argument(
        "--orientation",
        default=None,
        help="JSON file with this union's print_orientation.py result; drives the "
        "recipe's orientation field",
    )
    parser.add_argument(
        "--attempts-log",
        default=None,
        help="Path to the per-attempt telemetry log (default: attempts.jsonl alongside --script)",
    )
    parser.add_argument(
        "--previous",
        default=None,
        help="The previous round's gate report; adds `delta` (resolved / regressed findings)",
    )
    args = parser.parse_args()

    from units import InputFileError, read_json

    try:
        orientation = read_json(args.orientation, "orientation file") if args.orientation else None
        previous = read_json(args.previous, "previous gate report") if args.previous else None
        report = run_gate(
            args.script,
            args.plan,
            stl_path=args.stl,
            stl_dir=args.stl_dir,
            model_3mf_path=args.model_3mf,
            orientation=orientation,
            attempts_log=args.attempts_log,
        )
        import oracle

        oracle.apply_rounds(report["issues"], previous)
        if previous is not None:
            report["delta"] = gate_delta(previous, report)
    except InputFileError as e:
        report = {
            "passed": False,
            "issues": [
                {
                    "source": "quality_gate",
                    "severity": "error",
                    "type": "file_error",
                    "message": e.message,
                    "hint": "check the path, or re-run the step that writes the file",
                    "action": "ask_user",
                }
            ],
            "print_recipe": None,
        }

    print(json.dumps(report, indent=2))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    from log import timed_cli

    timed_cli("quality_gate", main)
