#!/usr/bin/env python3
"""Print-orientation optimizer: choose how a union sits on the bed.

For a union mesh in its build pose, enumerate stable bed-down orientations
(convex-hull resting facets + the six axis-aligned faces) and score each on:

  - strength: how well the part's load direction stays in the layer plane
    (perpendicular to build +Z). FDM is weakest ACROSS layers under tension,
    bending, or shear -- those stress the interlayer bond -- so for those load
    types a load that runs along Z is the worst case: Score = 1 - |load_after_rotation
    . Z|. Strength is orientation-neutral (1.0 for every pose, so support/bed-contact
    decide) when either no load is declared -- the optimizer does NOT guess a load
    axis from geometry; the planner declares `load.dir` (asking the user when the
    load path is unclear) -- or the declared `load.type` is COMPRESSION (a resting
    weight pressing straight down through a base/plinth/pedestal doesn't stress the
    interlayer bond). See `load` in `build_plan_schema.json` and `--load*` below.
    `--fem-stress` replaces this direction cosine with a solved failure index
    (1 - fi_p99) from `fem_check.py`, per matching candidate, when supplied with an
    `ok` result; an unmatched candidate or an absent/skipped result falls back to
    the direction-cosine measure unchanged (see the `fem-stress-advisor` capability).
  - support: downward-facing area above the overhang limit at that pose (a
    slicer-free proxy for support volume; less is better), with bed contact area as
    a tiebreaker (more contact prints more reliably).
  - visual: cosmetic-surface-down reward minus a gentle-incline penalty -- rewards
    orienting the declared/inferred `show_face` against the smooth bed and
    discounts shallow (under 45 deg) inclines that stair-step visibly.

Selection is mode-driven (`optimize_for`): `strength` (default) picks best strength
first; `min_support` picks least (severity-weighted) support first; `visual_quality`
picks best visual first; `min_build_height` picks the lowest posed profile first. Each
uses a tolerance band on its primary key with the remaining scores as deterministic
tiebreakers. The load and cosmetic directions are the part's declared `load.dir` /
`show_face.dir` when present and geometry-inferred otherwise.

The support score is a severity-weighted cost (steeper overhangs cost more), not a raw
overhang area; see `mesh_io.support_cost`.

The recommended orientation is emitted as a rotation in the placement.py
convention (ordered X/Y/Z steps), so the model export can apply it the same way
it applies a `placement`. It is distinct from the union's assembly-pose
`placement` and never overwrites it.

Usage:
    python3 print_orientation.py union.stl --overhang-max-deg 45
    python3 print_orientation.py union.stl --overhang-max-deg 45 --load 1,0,0
    python3 print_orientation.py union.stl --overhang-max-deg 45 \\
        --load 0,0,1 --load-type compression
    python3 print_orientation.py union.stl --optimize-for visual_quality \\
        --show-face 0,0,1
    python3 print_orientation.py union.stl --fem-stress fem_result.json
"""

import argparse
import json
import sys
import time
from collections.abc import Callable

import numpy as np
import trimesh
from scipy.spatial import ConvexHull
from trimesh.transformations import euler_from_matrix

from freshness import script_hash
from mesh_io import (
    BRIDGE_COST_FACTOR,
    BRIDGE_MAX_MM,
    bed_contact_mask,
    bed_mask_from,
    edge_lookup,
    load_mesh,
    support_cost,
    up_facing_incline_area,
)

# A candidate primary score within this band of the best is treated as tied, so the
# decision falls to the next key. Prevents jitter between near-identical poses.
STRENGTH_BAND = 0.02
# Support tie band used when minimizing support (weighted support-cost units).
SUPPORT_BAND = 1.0
# Visual-score tie band used when optimizing for visual quality.
VISUAL_BAND = 0.02
# Build-height tie band (mm) used when minimizing build height.
BUILD_HEIGHT_BAND_MM = 0.5
# Minimum seconds between progress lines from the candidate loop.
PROGRESS_INTERVAL_S = 2.0
# The exact support cost is rounded to 3 decimals (twice); lower bounds are widened by this
# so rounding can never push a candidate that could tie the incumbent past the prune test.
SUPPORT_ROUNDING_SLACK = 0.002
# Two bed-down normals within this angle are the same resting face.
NORMAL_MERGE_DEG = 5.0
# Severity exponent (OV_H) for the weighted support cost: > 1 so near-horizontal
# overhangs cost disproportionately more than ones just past the limit.
OV_H = 2.0
SUPPORT_EXPONENT = OV_H
# Area-dominant directions added as orientation candidates (top-N by area).
AREA_CUMULATION_TOP_N = 10
# Slopes shallower than this (from horizontal) are effectively flat: no stepping.
FLAT_EPS_DEG = 5.0
# Surfaces sloped under this from horizontal stair-step visibly (gentle inclines).
GENTLE_INCLINE_MAX_DEG = 45.0
# How heavily gentle-incline area discounts the cosmetic-face-down reward.
VISUAL_INCLINE_WEIGHT = 1.0
# Selectable print-orientation objectives.
OPTIMIZE_MODES = (
    "strength",
    "min_support",
    "visual_quality",
    "min_build_height",
    "min_print_time",
)
# Print-time tie band (s) used when optimizing for min_print_time.
PRINT_TIME_BAND_S = 5.0
# Load types recognized for strength scoring. tension/bending/shear all stress the
# interlayer bond and keep the existing layer-plane-alignment scoring; compression
# does not, so it scores as orientation-neutral (see _strength_score).
LOAD_TYPES = ("tension", "compression", "bending", "shear")
_DOWN = np.array([0.0, 0.0, -1.0])
_UP = np.array([0.0, 0.0, 1.0])
_AXIS_NORMALS = [
    np.array([1.0, 0.0, 0.0]),
    np.array([-1.0, 0.0, 0.0]),
    np.array([0.0, 1.0, 0.0]),
    np.array([0.0, -1.0, 0.0]),
    np.array([0.0, 0.0, 1.0]),
    np.array([0.0, 0.0, -1.0]),
]


def _unit(vec: np.ndarray) -> np.ndarray:
    """Return the unit vector; unchanged direction, length 1."""
    norm = np.linalg.norm(vec)
    return vec / norm if norm else vec


def _area_cumulation_normals(
    mesh: trimesh.Trimesh, top_n: int = AREA_CUMULATION_TOP_N
) -> list[np.ndarray]:
    """Top-N face directions by accumulated area (area-weighted normal buckets).

    Faces sharing a direction (within rounding) accumulate their areas; the
    directions carrying the most total area are the most likely stable resting
    faces. Returns up to `top_n` unit normals, most-area first. Cheap and
    bounded, complementing the convex-hull facets on dense/organic meshes where
    a large planar region may be split across many hull facets.
    """
    normals = np.asarray(mesh.face_normals)
    areas = np.asarray(mesh.area_faces)
    keys = np.round(normals, 2) + 0.0  # +0.0 folds -0.0 into 0.0
    _, first, inv = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    total = np.zeros(len(first))
    weighted = np.zeros((len(first), 3))
    np.add.at(total, inv, areas)
    np.add.at(weighted, inv, normals * areas[:, None])
    # first-seen bucket order, then stable area-descending (ties keep first-seen order)
    seen = np.argsort(first)
    ranked = seen[np.argsort(-total[seen], kind="stable")]
    return [_unit(weighted[b]) for b in ranked[:top_n]]


def enumerate_candidate_normals(
    mesh: trimesh.Trimesh, merge_deg: float = NORMAL_MERGE_DEG
) -> list[np.ndarray]:
    """Bed-down normals to test: hull facets + 6 axis faces + area-dominant dirs.

    A part rests stably on a convex-hull face, so each unique hull-facet outward
    normal is a candidate "down" direction; the axis-aligned six are always
    included as a baseline; and the area-cumulation source adds directions that
    carry the most face area (catching large flat regions the hull may fragment).
    Normals within `merge_deg` are deduplicated so the set stays bounded.
    """
    normals: list[np.ndarray] = [n.copy() for n in _AXIS_NORMALS]
    try:
        hull_normals = mesh.convex_hull.face_normals
    except Exception:
        hull_normals = np.empty((0, 3))
    for n in hull_normals:
        normals.append(_unit(np.asarray(n, dtype=float)))
    normals.extend(_area_cumulation_normals(mesh))

    cos_tol = np.cos(np.radians(merge_deg))
    kept: list[np.ndarray] = []
    for n in normals:
        if not any(float(np.dot(n, k)) >= cos_tol for k in kept):
            kept.append(n)
    return kept


def _rotation_to_bed(down_normal: np.ndarray) -> np.ndarray:
    """4x4 rotation mapping `down_normal` to -Z (lays that face on the bed)."""
    return np.asarray(trimesh.geometry.align_vectors(_unit(down_normal), _DOWN))


def _strength_score(
    rotation: np.ndarray, load_dir: np.ndarray | None, load_type: str = "tension"
) -> float:
    """1.0 when the rotated load lies in the layer plane, 0.0 when along build Z.

    Strength is orientation-neutral (always 1.0, leaving support/bed-contact to
    decide) in two cases:
    - `load_dir is None`: no load was declared. The optimizer does NOT guess a load
      axis from geometry -- an undeclared load must not fabricate a bending
      direction and tip a flat part onto its edge. The planner is responsible for
      declaring `load.dir`/`load.type` (asking the user when the load path is
      unclear); an absent load is treated as "no strength preference", not a guess.
    - `load_type == "compression"`: a resting weight doesn't stress the interlayer
      bond regardless of orientation, so no pose is penalized.
    """
    if load_dir is None or load_type == "compression":
        return 1.0
    load_after = rotation[:3, :3] @ _unit(load_dir)
    return round(1.0 - abs(float(load_after[2])), 6)


_bed_contact_mask = bed_contact_mask


def _fem_strength_lookup(
    fem_stress: dict | None, normal: np.ndarray, merge_deg: float = NORMAL_MERGE_DEG
) -> float | None:
    """1 - fi_p99 for the fem_stress candidate whose normal matches `normal` within
    `merge_deg` (the same angular tolerance enumerate_candidate_normals dedups with),
    or None when `fem_stress` is absent/skipped or no candidate matches (see
    `fem-stress-advisor`'s "Match candidates ... an unmatched candidate falls back to
    the declared-load measure for that candidate only")."""
    if not fem_stress or fem_stress.get("status") != "ok":
        return None
    cos_tol = np.cos(np.radians(merge_deg))
    unit_normal = _unit(normal)
    for candidate in fem_stress.get("candidates", []):
        fem_normal = _unit(np.asarray(candidate["normal"], dtype=float))
        if float(np.dot(unit_normal, fem_normal)) >= cos_tol:
            return round(1.0 - float(candidate["fi_p99"]), 6)
    return None


def _speed_lookup(
    speed_model: dict | None, normal: np.ndarray, merge_deg: float = NORMAL_MERGE_DEG
) -> dict | None:
    """The `toolpath_speed.py --emit-candidates` entry matching `normal`, or None when
    `speed_model` is absent/skipped or no candidate matches (mirrors
    `_fem_strength_lookup`'s normal-matching, the same tolerance
    `enumerate_candidate_normals` dedups with)."""
    if not speed_model or speed_model.get("status") != "ok":
        return None
    cos_tol = np.cos(np.radians(merge_deg))
    unit_normal = _unit(normal)
    for candidate in speed_model.get("candidates", []):
        if candidate.get("status") != "ok":
            continue
        cand_normal = _unit(np.asarray(candidate["normal"], dtype=float))
        if float(np.dot(unit_normal, cand_normal)) >= cos_tol:
            return candidate
    return None


def _support_metrics(
    posed: trimesh.Trimesh,
    overhang_deg: float,
    bridge_max_mm: float = BRIDGE_MAX_MM,
    contact_mask: np.ndarray | None = None,
    ctx: dict | None = None,
) -> tuple[float, float]:
    """Return (support_cost, bed_contact_area) for the mesh already posed.

    The support cost is severity-weighted (steeper overhangs cost more; see
    `mesh_io.support_cost`); lower is better. The flat face resting on the bed is
    supported by the bed, not by support material, so it is excluded from the
    cost. Bed contact is counted within one first-layer height of the floor, so a
    marginally non-coplanar resting face still counts as contact. `contact_mask` is the
    pose's bed-contact mask when the caller already has it; `ctx` pre-seeds the shared
    bridge-detection arrays (see `mesh_io.overhang_regions`).
    """
    if contact_mask is None:
        contact_mask = _bed_contact_mask(posed)
    bed_contact = float(posed.area_faces[contact_mask].sum())
    cost = support_cost(posed, overhang_deg, OV_H, contact_mask, bridge_max_mm, ctx)
    return round(cost, 3), round(bed_contact, 3)


def _infer_show_face(mesh: trimesh.Trimesh) -> np.ndarray:
    """Cosmetic surface guess: the outward normal of the largest planar facet.

    A part's most prominent flat face is the most likely "display" surface, so its
    outward normal (in the build pose) is used as the cosmetic direction when
    the plan does not declare one. Falls back to the largest single triangle when
    the mesh has no coplanar facets.
    """
    facets = mesh.facets
    if len(facets):
        largest = int(np.argmax(mesh.facets_area))
        return _unit(np.asarray(mesh.facets_normal[largest], dtype=float))
    largest_tri = int(np.argmax(mesh.area_faces))
    return _unit(np.asarray(mesh.face_normals[largest_tri], dtype=float))


def _gentle_incline_fraction(posed: trimesh.Trimesh, on_bed: np.ndarray | None = None) -> float:
    """Fraction of visible face area that is a gentle (stair-stepping) incline.

    At the candidate pose, a face's slope from horizontal is the angle between its
    normal and the build axis Z (0 = flat top/bottom, 90 = vertical wall). Faces
    sloped within (FLAT_EPS_DEG, GENTLE_INCLINE_MAX_DEG) stair-step visibly in FDM;
    near-flat and near-vertical faces do not. Faces resting on the bed are excluded
    (not visible; `on_bed` is the bed-contact mask when the caller already has it).
    Returns the bad-zone area over the total area (lower is better).
    """
    bed = on_bed if on_bed is not None else bed_contact_mask(posed)
    return _incline_fraction(posed.face_normals[:, 2], posed.area_faces, bed, float(posed.area))


def _incline_fraction(nz: np.ndarray, areas: np.ndarray, bed: np.ndarray, total: float) -> float:
    """Gentle-incline (stair-stepping) area over `total` from per-face normal z, bed excluded."""
    if total <= 0.0:
        return 0.0
    slope = np.degrees(np.arccos(np.clip(np.abs(nz), 0.0, 1.0)))
    gentle = (slope > FLAT_EPS_DEG) & (slope < GENTLE_INCLINE_MAX_DEG)
    return round(float(areas[gentle & ~bed].sum()) / total, 6)


def _stability_metrics(
    posed: trimesh.Trimesh,
    center_mass: np.ndarray | None = None,
    contact_mask: np.ndarray | None = None,
) -> bool:
    """Whether the posed mesh rests stably (won't tip) on its bed-contact footprint.

    A resting body under gravity is stable when its center of mass, projected onto
    the bed plane (XY), falls within the convex hull of its support polygon (the
    bed-contact footprint). Fewer than 3 distinct footprint points (a point or
    knife-edge contact) can't form a polygon at all, so it is unstable outright.
    `center_mass` is the posed center of mass when the caller already has it (it is
    pose-covariant, so optimize_orientation rotates one value instead of re-integrating
    the mesh per candidate); otherwise it is computed from `posed`. `contact_mask` is
    the pose's bed-contact mask when the caller already has it.
    """
    if contact_mask is None:
        contact_mask = _bed_contact_mask(posed)
    com = posed.center_mass if center_mass is None else center_mass
    return _resting_stable(posed.triangles[contact_mask].reshape(-1, 3)[:, :2], com[:2])


def _resting_stable(contact_xy: np.ndarray, com_xy: np.ndarray) -> bool:
    """True when `com_xy` lies inside the convex hull of the bed-contact footprint points."""
    footprint = np.unique(np.round(contact_xy, 6), axis=0)
    if len(footprint) < 3:
        return False
    try:
        hull = ConvexHull(footprint)
    except Exception:
        return False
    eqs = hull.equations
    return bool(np.all(eqs[:, :2] @ com_xy + eqs[:, 2] <= 1e-7))


def _visual_metrics(
    posed: trimesh.Trimesh,
    rotation: np.ndarray,
    show_face_dir: np.ndarray,
    contact_mask: np.ndarray | None = None,
) -> tuple[float, float, float]:
    """Return (visual, cosmetic_down, gentle_incline_fraction) for the pose.

    `cosmetic_down` is how nearly the cosmetic surface faces the bed after rotation
    (1.0 straight down for the smoothest first-layer finish, 0.0 up or sideways).
    The visual score rewards that and discounts the gentle-incline area; higher is
    a more visually favorable orientation.
    """
    incline = _gentle_incline_fraction(posed, contact_mask)
    return _visual_from(rotation, show_face_dir, incline)


def _visual_from(
    rotation: np.ndarray, show_face_dir: np.ndarray, incline: float
) -> tuple[float, float, float]:
    """(visual, cosmetic_down, incline) from the rotation and the pose's gentle-incline fraction."""
    cosmetic_after = rotation[:3, :3] @ _unit(show_face_dir)
    cosmetic_down = max(0.0, float(np.dot(cosmetic_after, _DOWN)))
    visual = cosmetic_down - VISUAL_INCLINE_WEIGHT * incline
    return round(visual, 6), round(cosmetic_down, 6), incline


def _rotation_to_placement(rotation: np.ndarray) -> list[dict]:
    """Decompose a rotation into ordered X/Y/Z steps (placement.py convention).

    placement.to_matrix composes steps as Rz @ Ry @ Rx, which is exactly the
    'sxyz' (static X-Y-Z) Euler convention, so the decomposed angles reconstruct
    the same orientation when applied in [X, Y, Z] order.
    """
    ax, ay, az = euler_from_matrix(rotation, axes="sxyz")
    return [
        {"axis": "X", "angle_deg": round(float(np.degrees(ax)), 4)},
        {"axis": "Y", "angle_deg": round(float(np.degrees(ay)), 4)},
        {"axis": "Z", "angle_deg": round(float(np.degrees(az)), 4)},
    ]


def _build_height(posed: trimesh.Trimesh) -> float:
    """Posed bounding-box extent along build Z (the print height at this pose)."""
    return round(float(posed.extents[2]), 3)


def _select(
    candidates: list[dict], optimize_for: str, strength_band: float = STRENGTH_BAND
) -> dict:
    """Pick a candidate by the requested optimization mode (lexicographic).

    Each mode chooses a primary score with a tolerance band so near-ties fall to
    the next key; `idx` is the final deterministic tiebreak in every mode.

    - strength: best strength, ties by least support, then most bed contact.
    - min_support: least support, ties by best strength, then most bed contact.
    - visual_quality: best visual, ties by best strength, then least support.
    - min_build_height: least build height, ties by best strength, then least support.
    - min_print_time: least estimated total print time (when a speed model was
      supplied; falls back to `min_build_height`'s ordering otherwise, since build
      height is the only print-time-correlated quantity available without one), ties
      by best strength, then least support.

    Before applying the mode's ordering, candidates are restricted to stable ones
    (those that won't tip over on the bed) whenever at least one is stable; a
    candidate without a `stable` key is treated as stable (older/synthetic
    candidate dicts, e.g. in unit tests). If none are stable, the full set is used
    so a recommendation is still produced.
    """
    stable_candidates = [c for c in candidates if c.get("stable", True)]
    if stable_candidates:
        candidates = stable_candidates
    if optimize_for == "min_support":
        best = min(c["support"] for c in candidates)
        contenders = [c for c in candidates if c["support"] - best <= SUPPORT_BAND]
        return min(contenders, key=lambda c: (-c["strength"], -c["bed_contact"], c["idx"]))
    contenders = _band_contenders(candidates, optimize_for, strength_band)
    if optimize_for == "strength":
        return min(contenders, key=lambda c: (c["support"], -c["bed_contact"], c["idx"]))
    return min(contenders, key=lambda c: (-c["strength"], c["support"], c["idx"]))


def _band_contenders(candidates: list[dict], optimize_for: str, strength_band: float) -> list[dict]:
    """Candidates within the primary-score tolerance band, for every mode but `min_support`.

    The primary key of these modes never reads `support`, so the band can be taken before
    any support is scored (the pruned search relies on that).
    """
    if optimize_for == "visual_quality":
        best = max(c["visual"] for c in candidates)
        return [c for c in candidates if best - c["visual"] <= VISUAL_BAND]
    if optimize_for in ("min_build_height", "min_print_time"):
        pool, key, band = candidates, "build_height", BUILD_HEIGHT_BAND_MM
        timed = [c for c in candidates if c.get("total_time_s") is not None]
        if optimize_for == "min_print_time" and timed:
            pool, key, band = timed, "total_time_s", PRINT_TIME_BAND_S
        # Without a speed model, build height is the only print-time-correlated quantity,
        # so min_print_time falls back to min_build_height's exact ordering.
        best = min(c[key] for c in pool)
        return [c for c in pool if c[key] - best <= band]
    best = max(c["strength"] for c in candidates)
    return [c for c in candidates if best - c["strength"] <= strength_band]


def _pose_arrays(
    rotation: np.ndarray, normals: np.ndarray, centroids: np.ndarray, hull_verts: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """(normals_z, centroids_z, bed_mask, build_height) at a pose, without posing the mesh.

    A pose is a rotation, so every pose quantity is one row of it (`rotation[2]`) dotted
    with pose-independent arrays; the floor and the height come from the convex-hull
    vertices (a convex set has the same z extent as the mesh it bounds).
    """
    rz, tz = rotation[2, :3], rotation[2, 3]
    nz = normals @ rz
    centroids_z = centroids @ rz + tz
    hz = hull_verts @ rz + tz
    bed = bed_mask_from(nz, centroids_z, float(hz.min()))
    return nz, centroids_z, bed, round(float(np.ptp(hz)), 3)


def _raw_support_cost(
    nz: np.ndarray, areas: np.ndarray, bed: np.ndarray, overhang_deg: float
) -> float:
    """`support_cost` with every region counted as a non-bridge: an upper bound on it.

    Bridge detection only multiplies a region's cost by BRIDGE_COST_FACTOR, so the exact
    cost lies in [BRIDGE_COST_FACTOR x raw, raw]. Needs only face normals, not topology.
    """
    angles = np.degrees(np.arcsin(np.clip(-nz, 0.0, 1.0)))
    sel = (nz < 0) & (angles > overhang_deg) & ~bed
    lean = (angles[sel] - overhang_deg) / (90.0 - overhang_deg)
    return float((areas[sel] * np.power(lean, OV_H)).sum())


def _ticker(
    progress: Callable[[str], None] | None, label: str, total: int
) -> Callable[[int], None]:
    """Return `tick(done)`, which reports "<label> done/total, elapsed, ETA" at most every
    `PROGRESS_INTERVAL_S`; a no-op without a `progress` callback."""
    started = last = time.monotonic()

    def tick(done: int) -> None:
        nonlocal last
        now = time.monotonic()
        if progress and done and now - last >= PROGRESS_INTERVAL_S:
            last = now
            elapsed = now - started
            eta = elapsed / done * (total - done)
            progress(
                f"  orientation {label} {done}/{total} ({elapsed:.0f}s elapsed, ~{eta:.0f}s left)"
            )

    return tick


def _search_support(
    candidates: list[dict],
    optimize_for: str,
    strength_band: float,
    prune: bool,
    score_support: Callable[[dict], None],
    progress: Callable[[str], None] | None = None,
) -> list[dict]:
    """Exact-score support (via `score_support`) for the candidates that can still be selected.

    `candidates` carry every cheap score plus `support_lb`, a lower bound on the exact
    support cost. The pool is the stable candidates (all of them when none is stable),
    narrowed by the mode's primary band for every mode but `min_support`, and for
    `visual_quality`/`min_build_height`/`min_print_time` to the best strength (their next
    key). Pool members are scored in ascending lower-bound order and scoring stops once the
    next lower bound exceeds what the incumbent allows (best support, plus `SUPPORT_BAND`
    for `min_support`), so a candidate that could still tie or win is always scored. The
    scored list is a subset of the candidates `_select` would consider, containing its winner.
    With `prune=False` every candidate is scored.
    """
    if not prune:
        pool = candidates
    else:
        pool = [c for c in candidates if c["stable"]] or candidates
        if optimize_for != "min_support":
            pool = _band_contenders(pool, optimize_for, strength_band)
            if optimize_for != "strength":
                top = max(c["strength"] for c in pool)
                pool = [c for c in pool if c["strength"] == top]
    pool = sorted(pool, key=lambda c: (c["support_lb"], c["idx"]))
    slack = SUPPORT_BAND if optimize_for == "min_support" else 0.0
    tick = _ticker(progress, "exact candidate", len(pool))
    best = float("inf")
    scored = []
    for done, c in enumerate(pool):
        if prune and c["support_lb"] > best + slack:
            break
        tick(done)
        score_support(c)
        best = min(best, c["support"])
        scored.append(c)
    return sorted(scored, key=lambda c: c["idx"])


def optimize_orientation(  # noqa: PLR0913, PLR0915
    mesh: trimesh.Trimesh,
    overhang_deg: float,
    load_dir: list[float] | None = None,
    strength_band: float = STRENGTH_BAND,
    optimize_for: str = "strength",
    show_face: list[float] | None = None,
    load_type: str = "tension",
    bridge_max_mm: float = BRIDGE_MAX_MM,
    fem_stress: dict | None = None,
    speed_model: dict | None = None,
    progress: Callable[[str], None] | None = None,
    prune: bool = True,
) -> dict:
    """Choose the print orientation for a union mesh under the requested mode.

    `progress`, when given, receives status lines (candidate i/N, elapsed, ETA) at most
    every `PROGRESS_INTERVAL_S` seconds, first over the cheap scan of all candidates, then
    over the exact support scoring (its N is the pool that may need scoring; the stage can
    end earlier, see `_search_support`). `prune=False` scores every candidate's support
    exactly instead; the selected result is the same either way.

    `optimize_for` is one of `strength` (default), `min_support`,
    `visual_quality`, `min_build_height`, or `min_print_time`. `load_dir` is the
    principal load in
    the mesh's own frame and
    `show_face` is the cosmetic surface normal; both are inferred from geometry when
    None. `load_type` is one of `LOAD_TYPES`, default `tension`: `tension`/`bending`/
    `shear` keep the layer-plane-alignment strength scoring; `compression` makes
    strength orientation-neutral (see `_strength_score`) since a resting/compressive
    load doesn't stress the interlayer bond. Every candidate is scored on strength,
    support, and visual quality so the rationale can explain the trade-off
    regardless of mode. `fem_stress` is an optional `fem_check.py` JSON result
    (parsed dict); when its `status` is `"ok"`, each candidate's strength is
    `1 - fi_p99` from its matching entry there instead of the load-direction
    cosine -- a solved, geometry-aware strength. A candidate with no matching
    fem_stress entry, an absent `fem_stress`, or a `"skipped"` result falls back to
    the load-direction measure exactly as without this argument. `speed_model` is an
    optional `toolpath_speed.py --emit-candidates` JSON result; when its `status` is
    `"ok"`, each candidate matching an `"ok"` entry there (by normal) additionally
    carries an estimated total print time, `speed_efficiency`, and stall state, which
    `min_print_time` mode orders on. Without it, `min_print_time` falls back to
    `min_build_height`'s ordering and no candidate carries the print-time fields.
    Returns the recommended rotation (placement convention), the score breakdown, the
    inputs used, and a human-readable rationale.
    """
    if optimize_for not in OPTIMIZE_MODES:
        raise ValueError(f"optimize_for must be one of {OPTIMIZE_MODES}, got {optimize_for!r}")
    if load_type not in LOAD_TYPES:
        raise ValueError(f"load_type must be one of {LOAD_TYPES}, got {load_type!r}")

    load_declared = load_dir is not None
    load_vec = np.asarray(load_dir, dtype=float) if load_declared else None
    show_face_inferred = show_face is None
    show_vec = _infer_show_face(mesh) if show_face_inferred else np.asarray(show_face, dtype=float)

    # Pose-independent data is computed once on a working copy: topology caches are carried
    # through each candidate's copy + apply_transform, and the center of mass is rotated
    # per candidate instead of re-integrating the mesh. (Do not set trimesh's center_mass
    # override here: it changes the data hash and wipes the warmed caches.)
    base = mesh.copy()
    base.face_adjacency, base.face_adjacency_edges, base.edges_sorted, base.face_normals  # noqa: B018  # pyright: ignore[reportUnusedExpression]
    com0 = np.append(base.center_mass, 1.0)
    base_areas = np.asarray(base.area_faces)  # rotation-invariant: shared by every pose
    base_centroids = np.asarray(base.triangles_center)  # per-pose z is one dot product
    base_keys, base_pairs = edge_lookup(base)  # connectivity: rotation-invariant

    normals = enumerate_candidate_normals(mesh)
    base_normals = np.asarray(base.face_normals)
    base_verts = np.asarray(base.vertices)
    base_faces = np.asarray(base.faces)
    try:
        hull_verts = np.asarray(mesh.convex_hull.vertices)
    except Exception:
        hull_verts = base_verts
    total_area = float(base_areas.sum())

    # Pre-pass: everything except the exact (bridge-aware) support cost, for every candidate,
    # straight from rotated normals. The raw support cost bounds the exact one from both sides.
    scan_tick = _ticker(progress, "scan candidate", len(normals))
    candidates = []
    for idx, normal in enumerate(normals):
        scan_tick(idx)
        rotation = _rotation_to_bed(normal)
        nz, _, bed, build_height = _pose_arrays(rotation, base_normals, base_centroids, hull_verts)
        incline = _incline_fraction(nz, base_areas, bed, total_area)
        visual, cosmetic_down, incline = _visual_from(rotation, show_vec, incline)
        fem_strength = _fem_strength_lookup(fem_stress, normal)
        if fem_strength is not None:
            strength, strength_source = fem_strength, "fem"
        else:
            strength = _strength_score(rotation, load_vec, load_type)
            strength_source = "declared_load" if load_declared else "neutral"
        bed_faces = np.flatnonzero(bed)
        footprint = base_verts[base_faces[bed_faces]].reshape(-1, 3) @ rotation[:3, :3].T
        stable = _resting_stable(footprint[:, :2] + rotation[:2, 3], (rotation @ com0)[:2])
        speed_entry = _speed_lookup(speed_model, normal)
        raw = _raw_support_cost(nz, base_areas, bed, overhang_deg)
        candidates.append(
            {
                "idx": idx,
                "rotation": rotation,
                "strength": strength,
                "strength_source": strength_source,
                "bed_contact": round(float(base_areas[bed_faces].sum()), 3),
                "visual": visual,
                "cosmetic_down": cosmetic_down,
                "gentle_incline_fraction": incline,
                "build_height": build_height,
                "stable": stable,
                "total_time_s": speed_entry.get("total_time_s") if speed_entry else None,
                "speed_efficiency": speed_entry.get("speed_efficiency") if speed_entry else None,
                "stalled": speed_entry.get("stalled") if speed_entry else None,
                "support_lb": BRIDGE_COST_FACTOR * raw - SUPPORT_ROUNDING_SLACK,
                "_bed_faces": bed_faces,
            }
        )

    def score_support(c: dict) -> None:
        """Exact bridge-aware support cost of one candidate (poses a copy of the mesh)."""
        posed = base.copy(include_cache=True)
        posed.apply_transform(c["rotation"])
        posed._cache["area_faces"] = base_areas
        centroids_z = base_centroids @ c["rotation"][2, :3] + c["rotation"][2, 3]
        contact_mask = np.zeros(len(base_faces), dtype=bool)
        contact_mask[c["_bed_faces"]] = True
        ctx = {"keys": base_keys, "pairs": base_pairs, "centroids_z": centroids_z}
        c["support"], _ = _support_metrics(posed, overhang_deg, bridge_max_mm, contact_mask, ctx)

    scored = _search_support(
        candidates, optimize_for, strength_band, prune, score_support, progress
    )
    n_candidates = len(candidates)
    unstable_excluded = any(c["stable"] for c in candidates) and any(
        not c["stable"] for c in candidates
    )
    candidates = scored
    chosen = _select(candidates, optimize_for, strength_band)

    # Cosmetic stair-step area at the chosen pose: up-facing faces in the gentle-incline
    # band. Reported by the quality gate (visual_quality only); distinct from the scoring
    # `gentle_incline_fraction` above (a both-faces fraction), which is left untouched.
    posed_chosen = base.copy(include_cache=True)
    posed_chosen.apply_transform(chosen["rotation"])
    cosmetic_slope_area = up_facing_incline_area(posed_chosen, FLAT_EPS_DEG, GENTLE_INCLINE_MAX_DEG)

    load_used = [round(float(v), 6) for v in _unit(load_vec)] if load_vec is not None else None
    show_used = [round(float(v), 6) for v in _unit(show_vec)]
    rationale = _rationale(
        chosen,
        optimize_for,
        overhang_deg,
        n_candidates,
        load_type,
        load_declared,
        unstable_excluded,
    )
    result = {
        "optimize_for": optimize_for,
        "rotate": _rotation_to_placement(chosen["rotation"]),
        "strength_score": chosen["strength"],
        "strength_source": chosen["strength_source"],
        "support_score": chosen["support"],
        "bed_contact_mm2": chosen["bed_contact"],
        "visual_score": chosen["visual"],
        "cosmetic_down": chosen["cosmetic_down"],
        "gentle_incline_fraction": chosen["gentle_incline_fraction"],
        "cosmetic_slope_area_mm2": cosmetic_slope_area,
        "build_height_mm": chosen["build_height"],
        "stable": chosen["stable"],
        "load_dir": load_used,
        "load_declared": load_declared,
        "load_type": load_type,
        "show_face": show_used,
        "show_face_inferred": show_face_inferred,
        "rationale": rationale,
    }
    # Print-time fields are present only when a --speed-model was supplied and matched
    # the chosen candidate; their absence leaves the result byte-identical to a run
    # without this capability.
    if chosen.get("total_time_s") is not None:
        result["total_time_s"] = chosen["total_time_s"]
        result["speed_efficiency"] = chosen["speed_efficiency"]
        result["stalled"] = chosen["stalled"]
    return result


def _rationale(
    chosen: dict,
    optimize_for: str,
    overhang_deg: float,
    n_candidates: int,
    load_type: str = "tension",
    load_declared: bool = True,
    unstable_excluded: bool = False,
) -> str:
    """Human-readable explanation naming the mode and the winning trade-off."""
    strength_source = chosen.get("strength_source", "declared_load" if load_declared else "neutral")
    strength_label = "FEM failure index (1 - fi_p99)" if strength_source == "fem" else "strength"
    common = (
        f"{strength_label} {chosen['strength']:.3f}, weighted support-cost "
        f"{chosen['support']:.1f} (overhang above {overhang_deg} deg), build height "
        f"{chosen['build_height']:.1f} mm, visual {chosen['visual']:.3f} "
        f"(cosmetic-down {chosen['cosmetic_down']:.2f}, "
        f"{chosen['gentle_incline_fraction'] * 100:.0f}% gentle-incline area)"
    )
    if strength_source == "fem":
        common += (
            ". strength scored from a solved FEM stress field (--fem-stress), not the "
            "declared-load direction cosine"
        )
    elif not load_declared:
        common += (
            ". no load declared: strength is orientation-neutral (the optimizer does not "
            "guess a load axis), so support/bed-contact decided -- declare load.dir in the "
            "plan if this part carries a real tension/bending/shear load"
        )
    elif load_type == "compression":
        common += (
            ". load_type=compression: strength is orientation-neutral "
            "(interlayer bond isn't stressed by a resting load), so support/bed-contact decided"
        )
    if unstable_excluded:
        common += ". unstable candidates (would tip over on the bed) were excluded from selection"
    if chosen.get("total_time_s") is not None:
        stall_note = " (minimum-layer-time stalled)" if chosen.get("stalled") else ""
        common += (
            f". estimated print time {chosen['total_time_s']:.0f}s, speed_efficiency "
            f"{chosen['speed_efficiency']:.0%}{stall_note}"
        )
    if optimize_for == "min_support":
        lead = "min_support: least support first, strength as tiebreaker"
    elif optimize_for == "visual_quality":
        lead = "visual_quality: best appearance first, strength then support as tiebreakers"
    elif optimize_for == "min_build_height":
        lead = "min_build_height: lowest profile first, strength then support as tiebreakers"
    elif optimize_for == "min_print_time":
        lead = (
            "min_print_time: least estimated print time first, strength then support as tiebreakers"
            if chosen.get("total_time_s") is not None
            else "min_print_time (no speed model supplied, using build height): lowest "
            "profile first, strength then support as tiebreakers"
        )
    else:
        lead = "strength: layer-plane strength first, support as tiebreaker"
    return f"{lead}. Chosen among {n_candidates} candidates: {common}."


def main() -> None:
    parser = argparse.ArgumentParser(description="Optimize a union's print orientation")
    parser.add_argument("stl", help="Union STL in its build pose")
    parser.add_argument(
        "--overhang-max-deg",
        type=float,
        default=45.0,
        help="Overhang angle above which support is needed (plan constraint)",
    )
    parser.add_argument(
        "--bridge-max-mm",
        type=float,
        default=BRIDGE_MAX_MM,
        help="Longest supported-both-sides span (mm) treated as a bridge, not an overhang",
    )
    parser.add_argument(
        "--load",
        default=None,
        help="Principal load direction 'x,y,z' in the build pose; omit for a "
        "strength-neutral part (no load axis is guessed)",
    )
    parser.add_argument(
        "--load-type",
        choices=LOAD_TYPES,
        default="tension",
        help=(
            "Load type (default: tension). tension/bending/shear keep layer-plane "
            "strength scoring; compression (a resting weight pressing straight "
            "down, e.g. a base/plinth/pedestal) makes strength orientation-neutral."
        ),
    )
    parser.add_argument(
        "--optimize-for",
        choices=OPTIMIZE_MODES,
        default="strength",
        help="Orientation objective (default: strength)",
    )
    parser.add_argument(
        "--show-face",
        default=None,
        help="Cosmetic surface normal 'x,y,z' in the build pose; omit to infer",
    )
    parser.add_argument(
        "--source-script",
        default=None,
        help="Part script that produced this STL; when given, the result is stamped with "
        "the script's provenance hash (source_script_hash) so a consumer can detect a "
        "later edit. Omit to leave the result unstamped.",
    )
    parser.add_argument(
        "--fem-stress",
        default=None,
        help="Path to a src/fem_check.py JSON result for this part; when its status is "
        "'ok', each candidate's strength is 1 - fi_p99 from its matching entry there "
        "instead of the load-direction cosine. Omit, or a 'skipped' result, leaves "
        "strength scoring exactly as without this flag.",
    )
    parser.add_argument(
        "--speed-model",
        default=None,
        help="Path to a src/toolpath_speed.py --emit-candidates JSON result for this "
        "union; when its status is 'ok', matching candidates carry an estimated total "
        "print time, speed_efficiency, and stall state, which min_print_time mode "
        "orders on. Omit, or a 'skipped' result, leaves scoring exactly as without "
        "this flag (min_print_time then falls back to min_build_height's ordering).",
    )
    args = parser.parse_args()

    load_dir = None
    if args.load:
        load_dir = [float(v) for v in args.load.split(",")]
    fem_stress = None
    if args.fem_stress:
        with open(args.fem_stress, encoding="utf-8") as f:
            fem_stress = json.load(f)
    speed_model = None
    if args.speed_model:
        with open(args.speed_model, encoding="utf-8") as f:
            speed_model = json.load(f)
    show_face = None
    if args.show_face:
        show_face = [float(v) for v in args.show_face.split(",")]

    mesh = load_mesh(args.stl)
    result = optimize_orientation(
        mesh,
        args.overhang_max_deg,
        load_dir,
        optimize_for=args.optimize_for,
        show_face=show_face,
        load_type=args.load_type,
        bridge_max_mm=args.bridge_max_mm,
        fem_stress=fem_stress,
        speed_model=speed_model,
        progress=lambda line: print(line, file=sys.stderr, flush=True),
    )
    if args.source_script:
        result["source_script_hash"] = script_hash(args.source_script)
    print(json.dumps(result, indent=2))
    sys.exit(0)


if __name__ == "__main__":
    main()
