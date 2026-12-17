#!/usr/bin/env python3
"""FEM stress advisor: solve a declared load case on a part's STEP geometry.

Tet-meshes only the part's wall-thickness shell -- built from its exported STEP via
OCC's `addThickSolid`, one uniform thickness from the plan's `constraints.wall_min_mm`
applied to every face -- never the full solid volume, since the interior is sparse
infill in a real print (see the `fem-wall-shell-solve` design doc). Solves ONE
linear-static isotropic load case (scikit-fem) on that shell, and evaluates an
anisotropic FDM failure index for every candidate print orientation by rotating the
solved stress tensor -- one solve serves every candidate (see the `fem-stress-advisor`
design doc). Every boundary condition is resolved from the part's declared `load`
(magnitude_n, applied_at, applied_dir, grounded_at) and its named `interfaces[]`;
nothing is inferred from the bounding box or any other geometric heuristic. Each anchor
resolves to a patch of the meshed part's outer surface located by its `position_mm` and
`axis`: a `diameter_mm` interface to the bore wall around that axis (fastener patch), a
`size_mm` interface to the outermost face whose outward normal matches the axis inside
the [w, h] rectangle (contact patch). An empty patch, a contact patch covering under half
its declared area, or a bore patch off its axis is a mis-declared anchor and skips the
solve rather than solving on the wrong region. The load is spread over the applied patch
by area.

This is an ADVISOR, never a gate: it always exits 0, adds no quality_gate.py
stage, and a high failure index is reported, not blocked on. Any missing input
(no load case declared, an anchor naming an interface without position_mm or axis, an
unrecognized material) or missing dependency (the optional `fem` group not
installed) degrades to `{"status": "skipped", "reason": ...}`, also exit 0.

Usage:
    python3 fem_check.py part.step --plan BUILD_PLAN.json --part bracket --mesh-size 1.5

Mesh size is required, not defaulted: convergence is the one thing about an FEM
result a reader must be able to interrogate (see `fem-stress-advisor` design's
"Mesh size is the author's, not a default"). An implausible result -- extreme
concentration ratio, a failure index the geometry doesn't suggest, an unexpected
peak location -- is grounds to re-run at a smaller --mesh-size and compare
fi_p99 between the two runs before citing either.
"""

import argparse
import json
import math
import os
import sys
from typing import Any

import numpy as np

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_MATERIALS_PATH = os.path.join(_THIS_DIR, "material_properties.json")

# fi_max / fi_p99 above this is reported as a stress concentration (peak confined to a
# small neighbourhood -- characteristic of a sharp re-entrant corner, not an undersized
# section); at or below, the elevated stress is spread over a real volume. Starting
# value, not derived -- see the design doc's Open Questions (needs calibrating against a
# filleted/unfilleted reference pair).
CONCENTRATION_THRESHOLD = 3.0

# Anchor guard (starting values, not calibrated): a contact patch must cover at least this
# fraction of its declared size_mm area; a fastener patch's centroid must sit within this
# fraction of the bore radius of its axis (a full bore centres on it, a half-bore sits
# ~0.64 r off). A contact face's outward normal must be within 30 deg of the axis.
MIN_PATCH_COVERAGE = 0.5
MAX_BORE_OFFSET = 0.25
CONTACT_COS = float(np.cos(np.radians(30.0)))


def _load_json(path: str) -> Any:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _skip(reason: str) -> dict:
    return {"status": "skipped", "reason": reason}


def _resolve_part(plan: dict, part_id: str) -> dict | None:
    for part in plan.get("parts", []):
        if part.get("id") == part_id:
            return part
    return None


def _resolve_material(plan: dict, materials_path: str = _MATERIALS_PATH) -> dict | None:
    """The plan's material's entry from material_properties.json, or None."""
    material = plan.get("material")
    props = _load_json(materials_path)
    return props["materials"].get(material)


def _resolve_interface(part: dict, name: str) -> tuple[dict | None, str | None]:
    """Return (interface, None) or (None, reason) for a named interfaces[] entry."""
    for interface in part.get("interfaces", []):
        if interface.get("name") == name:
            if not interface.get("position_mm"):
                return None, f"interface '{name}' has no position_mm"
            if not interface.get("diameter_mm") and not interface.get("size_mm"):
                return None, f"interface '{name}' has no diameter_mm or size_mm (no footprint)"
            if not interface.get("axis") or not np.any(interface["axis"]):
                return None, (
                    f"interface '{name}' has no axis (bore axis for diameter_mm, outward "
                    "face normal for size_mm)"
                )
            return interface, None
    return None, f"interface '{name}' not found on this part"


def _surface(points: np.ndarray, tets: np.ndarray, boundary_tris: np.ndarray) -> dict:
    """Boundary triangles with outward unit normals, areas and centroids. Each normal is
    oriented away from the fourth node of the tet that owns the triangle (gmsh's winding
    is not trusted; the shell has two closed boundaries, outer and cavity)."""
    n = len(points)
    faces = np.sort(tets[:, [[1, 2, 3], [0, 2, 3], [0, 1, 3], [0, 1, 2]]], axis=2).reshape(-1, 3)
    keys = (faces[:, 0] * n + faces[:, 1]) * n + faces[:, 2]
    bt = np.sort(boundary_tris, axis=1)
    bkeys = (bt[:, 0] * n + bt[:, 1]) * n + bt[:, 2]
    order = np.argsort(keys)
    opposite = tets.reshape(-1)[order[np.searchsorted(keys[order], bkeys)]]

    a, b, c = (points[boundary_tris[:, i]] for i in range(3))
    cross = np.cross(b - a, c - a)
    norm = np.linalg.norm(cross, axis=1)
    normals = cross / norm[:, None]
    inward = np.einsum("ij,ij->i", normals, points[opposite] - a) > 0
    normals[inward] *= -1
    return {
        "tris": boundary_tris,
        "normals": normals,
        "areas": norm / 2.0,
        "centroids": (a + b + c) / 3.0,
    }


def _fastener_patch(
    surf: dict, points: np.ndarray, center: np.ndarray, axis: np.ndarray, r: float, tol: float
) -> np.ndarray:
    """Mask of the bore-wall triangles: every node at radius `r` (within `tol`) of the axis
    line through `center`, normal near-perpendicular to the axis."""
    rel = points[surf["tris"]] - center
    radial = rel - (rel @ axis)[..., None] * axis
    on_wall = (np.abs(np.linalg.norm(radial, axis=2) - r) <= tol).all(axis=1)
    return on_wall & (np.abs(surf["normals"] @ axis) < 0.5)


def _contact_patch(
    surf: dict, center: np.ndarray, axis: np.ndarray, w: float, h: float, tol: float
) -> np.ndarray:
    """Mask of the outermost face facing `+axis` inside the [w, h] rectangle. w and h run
    along the two build-pose coordinate axes other than the one `axis` is closest to, in
    x, y, z order (approximate for an oblique axis). The face must lie within max(w, h)
    of `center` along the axis, so `center` may sit on the face or at the pad's centre."""
    u, v = (np.eye(3)[i] for i in range(3) if i != int(np.argmax(np.abs(axis))))
    rel = surf["centroids"] - center
    along = rel @ axis
    mask = (
        (surf["normals"] @ axis > CONTACT_COS)
        & (np.abs(rel @ u) <= w / 2.0 + tol)
        & (np.abs(rel @ v) <= h / 2.0 + tol)
        & (np.abs(along) <= max(w, h))
    )
    if mask.any():
        mask &= along >= along[mask].max() - tol
    return mask


def _resolve_patch(
    role: str, name: str, iface: dict, surf: dict, points: np.ndarray, tol: float
) -> tuple[dict | None, str | None]:
    """Resolve one anchor to its surface patch, or (None, skip_reason) when the patch is
    empty or does not resemble the declared interface (the mis-declared-anchor guard)."""
    center = np.asarray(iface["position_mm"], dtype=float)
    axis = np.asarray(iface["axis"], dtype=float)
    axis = axis / np.linalg.norm(axis)
    r = declared = 0.0
    if iface.get("diameter_mm"):
        kind, r = "fastener", float(iface["diameter_mm"]) / 2.0
        mask = _fastener_patch(surf, points, center, axis, r, tol)
    else:
        kind = "contact"
        w, h = (float(s) for s in iface["size_mm"])
        declared = w * h
        mask = _contact_patch(surf, center, axis, w, h, tol)
    if not mask.any():
        return None, (
            f"{role} '{name}': no surface of the part at position_mm along axis -- "
            "check position_mm/axis"
        )

    areas = surf["areas"][mask]
    area = float(areas.sum())
    centroid = (surf["centroids"][mask] * areas[:, None]).sum(axis=0) / area
    tris = surf["tris"][mask]
    if kind == "fastener":
        off = centroid - center
        offset = float(np.linalg.norm(off - (off @ axis) * axis))
        if offset > MAX_BORE_OFFSET * r:
            return None, (
                f"{role} '{name}': bore patch centroid sits {offset:.2f} mm off the axis "
                f"(> {MAX_BORE_OFFSET} x radius) -- the axis does not run down a bore; "
                "check position_mm/axis"
            )
        # Declared area of a full bore over the length the patch actually spans.
        length = float(np.ptp((points[np.unique(tris)] - center) @ axis))
        declared = 2.0 * np.pi * r * length
    coverage = area / declared if declared > 0 else 0.0
    if coverage < MIN_PATCH_COVERAGE:
        return None, (
            f"{role} '{name}': {kind} patch covers {coverage:.0%} of its declared area "
            f"(< {MIN_PATCH_COVERAGE:.0%}) -- check position_mm/axis/"
            f"{'diameter_mm' if kind == 'fastener' else 'size_mm'}"
        )
    summary: dict = {
        "name": name,
        "kind": kind,
        "coverage": round(coverage, 3),
    }
    summary.update(
        {
            "node_count": len(np.unique(tris)),
            "area_mm2": round(area, 3),
            "centroid_mm": [round(float(x), 3) for x in centroid],
        }
    )
    return {"summary": summary, "tris": tris, "areas": areas}, None


def _node_weights(tris: np.ndarray, areas: np.ndarray, n_nodes: int) -> np.ndarray:
    """Per-node share (summing to 1) of a uniform traction over the triangles: each
    triangle hands a third of its area to each of its nodes."""
    w = np.bincount(tris.reshape(-1), weights=np.repeat(areas / 3.0, 3), minlength=n_nodes)
    return w / w.sum()


def _resolve_boundary_conditions(part: dict) -> tuple[dict | None, str | None]:  # noqa: PLR0911
    """Resolve the part's `load` into applied/grounded interface footprints.

    Returns (bc_dict, None) on success, or (None, skip_reason). `bc_dict` has
    `magnitude_n`, `dir` (the applied traction direction, `applied_dir` or `dir`),
    `applied` (name, interface), and `grounded` (list of (name, interface)).
    """
    load = part.get("load")
    if not load:
        return None, "part declares no 'load'"
    magnitude_n = load.get("magnitude_n")
    if magnitude_n is None:
        return None, "load declares no magnitude_n"
    applied_at = load.get("applied_at")
    if not applied_at:
        return None, "load declares no applied_at"
    grounded_at = load.get("grounded_at")
    if not grounded_at:
        return None, "load declares no grounded_at"

    applied_iface, reason = _resolve_interface(part, applied_at)
    if applied_iface is None:
        return None, f"applied_at: {reason}"

    grounded = []
    for name in grounded_at:
        iface, reason = _resolve_interface(part, name)
        if iface is None:
            return None, f"grounded_at: {reason}"
        grounded.append((name, iface))

    direction = load.get("applied_dir") or load.get("dir")
    if not direction:
        return None, "load declares no dir or applied_dir to apply the traction along"

    return (
        {
            "magnitude_n": float(magnitude_n),
            "dir": np.asarray(direction, dtype=float),
            "applied": (applied_at, applied_iface),
            "grounded": grounded,
        },
        None,
    )


def _resolve_shell_thicknesses(plan: dict, plan_path: str | None = None) -> tuple[float, float]:
    """(wall_mm, topbot_mm) from the plan's `constraints` -- wall thickness is
    `constraints.wall_min_mm` directly (already the physical thickness the constraint
    represents, not re-derived through a wall-loop-count round-trip); top/bottom shell
    thickness is `constraints.top_bottom_layers` (default 4) times the layer height.

    The layer height is read from `profile.json`'s optional `motion` block next
    to `plan_path`, exactly as `quality_gate.py::_emit_print_recipe` reads it, so the two
    never quote different top/bottom-thickness numbers for the same plan; falls back to
    `nozzle_mm * 0.5` when no `motion` block is declared or `plan_path` is not given."""
    constraints = plan.get("constraints", {})
    wall_mm = constraints.get("wall_min_mm", 1.2)
    top_bottom_layers = constraints.get("top_bottom_layers", 4)

    from units import layer_height_mm

    topbot_mm = top_bottom_layers * layer_height_mm(plan, plan_path)
    return wall_mm, topbot_mm


def _thickness_mismatch_warning(wall_mm: float, topbot_mm: float) -> dict | None:
    """A `thickness_mismatch_warning` dict when the two shell thicknesses diverge by more
    than 25% -- the uniform-thickness solve treats every face the same, which gets less
    defensible as the profile's own wall and top/bottom settings diverge. None when
    they're within 25% of each other."""
    pct_diff = abs(wall_mm - topbot_mm) / max(wall_mm, topbot_mm)
    if pct_diff <= 0.25:
        return None
    return {
        "wall_min_mm": round(wall_mm, 4),
        "top_bottom_mm": round(topbot_mm, 4),
        "pct_diff": round(pct_diff, 4),
        "message": (
            f"wall thickness ({wall_mm:.2f} mm) and top/bottom shell thickness "
            f"({topbot_mm:.2f} mm) differ by {pct_diff:.0%} -- the solve's uniform-thickness "
            "assumption treats every face the same, which is less defensible the more these "
            "diverge"
        ),
    }


def _probe_dependencies() -> tuple[Any, Any, str | None]:
    """Import gmsh and skfem; return (gmsh, skfem, None) or (None, None, reason)."""
    try:
        import gmsh  # type: ignore[import-not-found]
    except ImportError:
        return (
            None,
            None,
            (
                "gmsh not installed (optional 'fem' dependency group; "
                "run 'uv sync --group fem' to enable the FEM advisor)"
            ),
        )
    try:
        import skfem  # type: ignore[import-not-found]
    except ImportError:
        return (
            None,
            None,
            (
                "scikit-fem not installed (optional 'fem' dependency group; "
                "run 'uv sync --group fem' to enable the FEM advisor)"
            ),
        )
    return gmsh, skfem, None


def mesh_step(gmsh_mod: Any, step_path: str, mesh_size: float, wall_thickness_mm: float) -> dict:
    """Tet-mesh only the part's wall-thickness shell (the material the slicer actually
    lays down solid), not its full solid volume -- ignoring infill gives a conservative
    lower bound on stiffness/strength (see the fem-wall-shell-solve design doc). Every
    face gets the same `wall_thickness_mm`, matching the slicer's own single "wall loops"
    setting (no vertical/horizontal split).

    Builds the hollow shell in two OCC steps, verified empirically against the pinned
    gmsh version (a bare `addThickSolid(tag, [], +offset)` with an empty excluded-face
    list does NOT hollow the solid in place -- it returns a new solid uniformly offset
    outward (positive) or inward (negative) from the original, not the wall material
    between the two):
    1. `addThickSolid(tag, [], -wall_thickness_mm)` (negative offset) on each solid volume
       gives the inward-offset cavity solid -- the shape of the void the slicer's infill
       region would occupy.
    2. `occ.cut([original], [cavity], removeTool=True)` subtracts that cavity from the
       original solid, leaving exactly the wall material as a single closed hollow solid
       whose outer boundary matches the original part -- consumes the original tag itself
       (per `removeTool`/the default `removeObject`), so nothing extra to remove before
       meshing.

    Returns node coords (n,3), tet node indices (m,4, 0-based into the node array), and
    boundary triangle node indices (k,3) for the print-orientation candidate enumeration.
    Raises on a gmsh failure (including a degenerate/self-intersecting shell on a local
    feature thinner than the wall thickness) -- the caller turns that into a skipped
    result."""
    gmsh_mod.initialize()
    try:
        gmsh_mod.option.setNumber("General.Terminal", 0)
        imported = gmsh_mod.model.occ.importShapes(step_path)
        solid_tags = [tag for dim, tag in imported if dim == 3]
        for tag in solid_tags:
            cavity = gmsh_mod.model.occ.addThickSolid(tag, [], -wall_thickness_mm)
            gmsh_mod.model.occ.cut([(3, tag)], cavity, removeTool=True)
        gmsh_mod.model.occ.synchronize()
        gmsh_mod.option.setNumber("Mesh.MeshSizeMax", mesh_size)
        gmsh_mod.model.mesh.generate(3)

        tags, xyz, _ = gmsh_mod.model.mesh.getNodes()
        points = np.asarray(xyz, dtype=float).reshape(-1, 3)
        tag_to_idx = {int(t): i for i, t in enumerate(tags)}

        etypes, etags, enodes = gmsh_mod.model.mesh.getElements(dim=3)
        tet_type_idx = list(etypes).index(4)  # 4 = 4-node (linear) tetrahedron
        tet_tags = np.asarray(enodes[tet_type_idx]).reshape(-1, 4)
        tets = np.vectorize(tag_to_idx.get)(tet_tags)

        setypes, _, senodes = gmsh_mod.model.mesh.getElements(dim=2)
        tri_type_idx = list(setypes).index(2)  # 2 = 3-node triangle
        tri_tags = np.asarray(senodes[tri_type_idx]).reshape(-1, 3)
        boundary_tris = np.vectorize(tag_to_idx.get)(tri_tags)
    finally:
        gmsh_mod.finalize()

    # getNodes() can return nodes not referenced by any tet (e.g. leftover lower-dimension
    # mesh entities from a boolean op) -- an unreferenced node contributes an all-zero row
    # to the global stiffness matrix, which is an exact (not just ill-conditioned)
    # singularity. Compact to only tet-referenced nodes and remap indices.
    used = np.unique(tets)
    if len(used) < len(points):
        remap = np.full(len(points), -1, dtype=int)
        remap[used] = np.arange(len(used))
        points = points[used]
        tets = remap[tets]
        boundary_tris = remap[boundary_tris]

    return {"points": points, "tets": tets, "boundary_tris": boundary_tris}


def solve_elasticity(
    skfem_mod: Any,
    points: np.ndarray,
    tets: np.ndarray,
    fixed_nodes: np.ndarray,
    load_weights: np.ndarray,
    load_dir: np.ndarray,
    magnitude_n: float,
    e_mpa: float,
    nu: float,
) -> dict:
    """Solve one linear-static isotropic case. Returns per-element stress tensors
    (n_elem, 3, 3) and their centroids (n_elem, 3), both in the mesh's own frame."""
    from skfem import (  # type: ignore[import-not-found]
        Basis,
        ElementTetP1,
        ElementVector,
        asm,
        condense,
    )
    from skfem import solve as skfem_solve  # type: ignore[import-not-found]
    from skfem.models.elasticity import linear_elasticity  # type: ignore[import-not-found]

    mesh = skfem_mod.MeshTet(points.T, tets.T, sort_t=True)
    basis = Basis(mesh, ElementVector(ElementTetP1()))

    mu = e_mpa / (2 * (1 + nu))
    lam = e_mpa * nu / ((1 + nu) * (1 - 2 * nu))
    stiffness = asm(linear_elasticity(lam, mu), basis)

    nodal_dofs = basis.nodal_dofs  # (3, n_nodes)
    force = np.zeros(basis.N)
    total = np.asarray(load_dir, dtype=float) / np.linalg.norm(load_dir) * magnitude_n
    for comp in range(3):
        force[nodal_dofs[comp, :]] += load_weights * total[comp]  # type: ignore[index]

    fixed_dofs = nodal_dofs[:, fixed_nodes].flatten()  # type: ignore[index]
    displacement = skfem_solve(*condense(stiffness, force, D=fixed_dofs))

    n_nodes = mesh.p.shape[1]
    u_nodal = np.zeros((n_nodes, 3))
    for comp in range(3):
        u_nodal[:, comp] = displacement[nodal_dofs[comp, :]]  # type: ignore[index]

    # Constant-strain tetrahedra (P1): stress is exactly constant per element, so a
    # per-element evaluation needs no quadrature. B-matrix via the barycentric-coordinate
    # gradients (edges from vertex 0 give the Jacobian; grad(lambda0) = -sum of the rest).
    p = mesh.p.T
    t = mesh.t.T
    n_elem = t.shape[0]
    sigmas = np.zeros((n_elem, 3, 3))
    centroids = p[t].mean(axis=1)
    for e in range(n_elem):
        verts = p[t[e]]
        disp = u_nodal[t[e]]
        edges = (verts[1:] - verts[0]).T
        grad123 = np.linalg.inv(edges).T
        grad0 = -grad123.sum(axis=0)
        grads = np.vstack([grad0, grad123])
        eps = np.zeros((3, 3))
        for i in range(4):
            eps += 0.5 * (np.outer(grads[i], disp[i]) + np.outer(disp[i], grads[i]))
        sigmas[e] = 2 * mu * eps + lam * np.trace(eps) * np.eye(3)

    return {"sigma": sigmas, "centroid": centroids}


def _rotation_to_bed(down_normal: np.ndarray) -> np.ndarray:
    """4x4 rotation mapping `down_normal` to -Z. Same operation as
    print_orientation._rotation_to_bed -- a fixed geometric transform (align a
    normal to -Z), not a policy decision, so it is replicated rather than
    importing a private symbol across the module boundary."""
    import trimesh

    norm = np.linalg.norm(down_normal)
    unit = down_normal / norm if norm else down_normal
    return np.asarray(trimesh.geometry.align_vectors(unit, np.array([0.0, 0.0, -1.0])))


def failure_index(sigma: np.ndarray, s_z: float, s_shear: float, s_inplane: float) -> float:
    """FI = max(sigma_zz/S_z, tau_z/S_shear, vm_inplane/S_inplane) for a stress tensor
    already rotated into the candidate's print pose (z = build direction)."""
    sigma_zz = sigma[2, 2]
    tau_xz, tau_yz = sigma[0, 2], sigma[1, 2]
    tau_z = float(np.hypot(tau_xz, tau_yz))
    sxx, syy, txy = sigma[0, 0], sigma[1, 1], sigma[0, 1]
    vm_inplane = float(np.sqrt(max(sxx**2 - sxx * syy + syy**2 + 3 * txy**2, 0.0)))
    return max(sigma_zz / s_z, tau_z / s_shear, vm_inplane / s_inplane)


def evaluate_orientations(
    sigmas: np.ndarray, boundary_mesh: Any, s_z: float, s_shear: float, s_inplane: float
) -> list[dict]:
    """Per candidate orientation (from print_orientation.enumerate_candidate_normals),
    rotate every element's stress tensor into that candidate's print pose and report
    fi_max / fi_p99 -- ONE solve serves every candidate; only the rotation changes."""
    from print_orientation import enumerate_candidate_normals

    candidates = []
    for idx, normal in enumerate(enumerate_candidate_normals(boundary_mesh)):
        rotation = _rotation_to_bed(normal)[:3, :3]
        rotated = np.einsum("ij,ejk,lk->eil", rotation, sigmas, rotation)
        fis = np.array(
            [failure_index(rotated[e], s_z, s_shear, s_inplane) for e in range(len(rotated))]
        )
        fi_max = float(fis.max())
        fi_p99 = float(np.percentile(fis, 99))
        candidates.append(
            {
                "idx": idx,
                "normal": [round(float(v), 6) for v in normal],
                "fi_max": round(fi_max, 4),
                "fi_p99": round(fi_p99, 4),
                "peak_element": int(np.argmax(fis)),
            }
        )
    return candidates


def _solve_hull(
    gmsh_mod: Any,
    skfem_mod: Any,
    step_path: str,
    mesh_size: float,
    wall_mm: float,
    bc: dict,
    material: dict,
) -> dict:
    """Mesh the hull at `wall_mm`, solve the declared load case and evaluate every
    candidate orientation. Returns the solved arrays and tables, or a skipped result."""
    try:
        meshed = mesh_step(gmsh_mod, step_path, mesh_size, wall_mm)
    except Exception as e:
        return _skip(f"gmsh meshing failed at {wall_mm:g} mm: {e}")

    points, tets, boundary_tris = meshed["points"], meshed["tets"], meshed["boundary_tris"]

    try:
        surf = _surface(points, tets, boundary_tris)
    except Exception as e:
        return _skip(f"boundary surface extraction failed: {e}")
    # Below the wall thickness, so a patch never reaches the cavity surface one wall in.
    tol = min(mesh_size, wall_mm) / 2.0

    applied_name, applied_iface = bc["applied"]
    applied, reason = _resolve_patch("applied_at", applied_name, applied_iface, surf, points, tol)
    if applied is None:
        return _skip(reason or "applied_at patch unresolved")
    load_weights = _node_weights(applied["tris"], applied["areas"], len(points))

    grounded_sets = []
    fixed_nodes_list = []
    for name, iface in bc["grounded"]:
        patch, reason = _resolve_patch("grounded_at", name, iface, surf, points, tol)
        if patch is None:
            return _skip(reason or "grounded_at patch unresolved")
        grounded_sets.append(patch["summary"])
        fixed_nodes_list.append(np.unique(patch["tris"]))
    fixed_nodes = np.unique(np.concatenate(fixed_nodes_list))

    try:
        solved = solve_elasticity(
            skfem_mod,
            points,
            tets,
            fixed_nodes,
            load_weights,
            bc["dir"],
            bc["magnitude_n"],
            material["E_mpa"],
            material["nu"],
        )
    except Exception as e:
        return _skip(f"FEM solve failed at {wall_mm:g} mm: {e}")

    import trimesh

    boundary_mesh = trimesh.Trimesh(vertices=points, faces=boundary_tris, process=False)
    s_z = material["s_z_mpa"]
    s_shear = material["s_shear_mpa"]
    s_inplane = material["s_inplane_mpa"]
    candidates = evaluate_orientations(solved["sigma"], boundary_mesh, s_z, s_shear, s_inplane)
    return {
        "points": points,
        "tets": tets,
        "applied": applied["summary"],
        "grounded_sets": grounded_sets,
        "sigmas": solved["sigma"],
        "centroids": solved["centroid"],
        "candidates": candidates,
        "min_extent_mm": float((points.max(axis=0) - points.min(axis=0)).min()),
    }


MAX_SEARCH_SOLVES = 8


def search_required_thickness(  # noqa: PLR0911
    solve_fn: Any, line_width_mm: float, wall_min_mm: float, safety_factor: float
) -> dict:
    """Smallest whole number of wall loops (thickness = loops * line_width_mm) at which the
    best candidate orientation's fi_p99 <= 1 / safety_factor. `solve_fn(thickness_mm)` returns
    `_solve_hull`'s dict or a skipped result. The search runs on loop counts because the
    slicer lays walls in whole loops, so a continuous t_req would not be printable.

    Floor trial at ceil(wall_min / line_width) loops; cap trial at the thickest hull that
    still leaves a cavity (strictly under half the smallest bbox extent); then a log-log
    secant clamped inside the (fail, pass) bracket, at most MAX_SEARCH_SOLVES solves."""
    target = 1.0 / safety_factor
    solves: list[dict] = []
    state: dict = {}

    def trial(loops: int) -> dict | None:
        thickness = round(loops * line_width_mm, 4)
        hull = solve_fn(thickness)
        if hull.get("status") == "skipped":
            return hull
        state.setdefault("extent", hull["min_extent_mm"])
        best = min(hull["candidates"], key=lambda c: c["fi_p99"])
        solves.append(
            {
                "loops": loops,
                "thickness_mm": thickness,
                "fi_p99": best["fi_p99"],
                "passes": best["fi_p99"] <= target,
                "candidate_idx": best["idx"],
                "candidate_normal": best["normal"],
            }
        )
        return None

    def block(verdict: str, passing: dict | None, converged: bool = True) -> dict:
        return {
            "status": "ok",
            "t_req_mm": passing["thickness_mm"] if passing else None,
            "wall_loops": passing["loops"] if passing else None,
            "verdict": verdict,
            "declared_wall_min_mm": wall_min_mm,
            "line_width_mm": line_width_mm,
            "safety_factor": safety_factor,
            "governing_candidate": (
                {"idx": passing["candidate_idx"], "normal": passing["candidate_normal"]}
                if passing
                else None
            ),
            "solves": [
                {k: v for k, v in r.items() if not k.startswith("candidate")} for r in solves
            ],
            "converged": converged,
            "hint": (
                "wall thickness alone does not meet the load case even with the thickest "
                "hull that leaves a cavity -- change the geometry, the load path or the material"
                if verdict == "solid_insufficient"
                else "the declared wall_min_mm already passes"
                if verdict == "floor_governs"
                else (
                    f"raise the wall to {passing['loops']} loops ({passing['thickness_mm']} mm)"
                    if passing
                    else ""
                )
            ),
            "assumptions": (
                "empty hull: only the wall shell carries load (infill ignored); thickness is "
                "uniform on every face; one global value, not regional; solved isotropically "
                "with FDM anisotropy only in the failure criterion; thickness is a whole "
                "number of wall loops"
            ),
        }

    loops_lo = max(1, math.ceil(wall_min_mm / line_width_mm - 1e-9))
    skipped = trial(loops_lo)
    if skipped:
        return skipped
    if solves[-1]["passes"]:
        return block("floor_governs", solves[-1])

    loops_cap = math.ceil(state["extent"] / 2 / line_width_mm) - 1
    if loops_cap <= loops_lo:
        return block("solid_insufficient", None)
    skipped = trial(loops_cap)
    if skipped:
        return skipped
    if not solves[-1]["passes"]:
        return block("solid_insufficient", None)

    fail, ok = solves[0], solves[-1]
    while ok["loops"] - fail["loops"] > 1 and len(solves) < MAX_SEARCH_SOLVES:
        guess = (fail["loops"] + ok["loops"]) // 2
        if fail["fi_p99"] > target > 0 and ok["fi_p99"] > 0:
            k = math.log(fail["fi_p99"] / ok["fi_p99"]) / math.log(ok["loops"] / fail["loops"])
            if k > 0:
                guess = math.ceil(fail["loops"] * (fail["fi_p99"] / target) ** (1 / k))
        guess = min(max(guess, fail["loops"] + 1), ok["loops"] - 1)
        skipped = trial(guess)
        if skipped:
            return skipped
        if solves[-1]["passes"]:
            ok = solves[-1]
        else:
            fail = solves[-1]
    return block("thicken", ok, converged=ok["loops"] - fail["loops"] == 1)


def run_fem_check(  # noqa: PLR0911
    step_path: str,
    plan: dict,
    part_id: str,
    mesh_size: float,
    materials_path: str = _MATERIALS_PATH,
    plan_path: str | None = None,
    required_thickness: bool = False,
    safety_factor: float | None = None,
) -> dict:
    """Resolve preconditions, mesh, solve, and evaluate -- or return a skipped result
    naming the first missing input or dependency. Never raises for an ordinary
    precondition miss; a gmsh/skfem exception during meshing or solving is caught and
    turned into a skipped result too (see the fem-stress-advisor spec's "Meshing
    fails" scenario)."""
    part = _resolve_part(plan, part_id)
    if part is None:
        return _skip(f"part '{part_id}' not found in plan")

    from units import union_materials

    if len({m for m, _c in union_materials(plan).values()}) > 1:
        return _skip(
            "plan uses more than one material; the solver models a single isotropic material"
        )

    material = _resolve_material(plan, materials_path)
    if material is None:
        return _skip(f"material '{plan.get('material')}' has no entry in material_properties.json")

    bc, reason = _resolve_boundary_conditions(part)
    if bc is None:
        return _skip(reason or "no load case to resolve")

    gmsh_mod, skfem_mod, reason = _probe_dependencies()
    if gmsh_mod is None:
        return _skip(reason or "FEM dependencies not available")

    wall_mm, topbot_mm = _resolve_shell_thicknesses(plan, plan_path)
    s_z = material["s_z_mpa"]
    s_shear = material["s_shear_mpa"]
    s_inplane = material["s_inplane_mpa"]

    hull = _solve_hull(gmsh_mod, skfem_mod, step_path, mesh_size, wall_mm, bc, material)
    if hull.get("status") == "skipped":
        return hull
    points, tets = hull["points"], hull["tets"]
    applied, grounded_sets = hull["applied"], hull["grounded_sets"]
    sigmas, centroids, candidates = hull["sigmas"], hull["centroids"], hull["candidates"]

    # Peak location + concentration ratio reported against the build pose solve
    # (orientation-independent), matching the part's own frame that engineering_rationale
    # and the author's edits are expressed in.
    fis_authored = np.array(
        [failure_index(sigmas[e], s_z, s_shear, s_inplane) for e in range(len(sigmas))]
    )
    fi_max = float(fis_authored.max())
    fi_p99 = float(np.percentile(fis_authored, 99))
    peak_idx = int(np.argmax(fis_authored))
    concentration = fi_max / fi_p99 if fi_p99 > 0 else float("inf")

    if concentration > CONCENTRATION_THRESHOLD:
        hint = (
            "stress concentration: the peak is confined to a small neighbourhood near "
            f"{[round(float(v), 2) for v in centroids[peak_idx]]} (build pose) -- "
            "characteristic of a sharp re-entrant corner, not an undersized section. "
            "Fillet the concave edge, or chamfer the bearing face at the load/ground "
            "interface, so the load distributes instead of terminating on an edge."
        )
    else:
        hint = (
            "distributed stress: the elevated failure index is spread over a real volume "
            "around " + f"{[round(float(v), 2) for v in centroids[peak_idx]]} (build pose) "
            "-- the section is genuinely undersized. Thicken it, or compare the candidate "
            "orientation table for a pose that keeps this load in the layer plane."
        )

    thickness_warning = _thickness_mismatch_warning(wall_mm, topbot_mm)

    result = {
        "status": "ok",
        "part_id": part_id,
        "material": plan.get("material"),
        "assumptions": (
            "solved isotropically (E, nu) in the part's build pose; FDM material "
            "anisotropy is applied only at the per-orientation failure criterion, not "
            "the stiffness; the solved geometry is the wall-thickness shell only "
            "(infill ignored) -- see the fem-wall-shell-solve design doc"
        ),
        "mesh": {
            "mesh_size_mm": mesh_size,
            "node_count": int(points.shape[0]),
            "element_count": int(tets.shape[0]),
            "shell_thickness_mm": wall_mm,
        },
        "boundary_conditions": {
            "magnitude_n": bc["magnitude_n"],
            "applied_dir": [round(float(v), 6) for v in bc["dir"] / np.linalg.norm(bc["dir"])],
            "applied": applied,
            "grounded": grounded_sets,
        },
        "authored_frame": {
            "fi_max": round(fi_max, 4),
            "fi_p99": round(fi_p99, 4),
            "peak_location_mm": [round(float(v), 3) for v in centroids[peak_idx]],
        },
        "concentration_ratio": round(concentration, 3),
        "concentration_threshold": CONCENTRATION_THRESHOLD,
        "hint": hint,
        "candidates": candidates,
    }
    if thickness_warning is not None:
        result["thickness_mismatch_warning"] = thickness_warning
    if required_thickness:
        from units import printer_limits

        limits = printer_limits(plan, plan_path)
        found = search_required_thickness(
            lambda t: _solve_hull(gmsh_mod, skfem_mod, step_path, mesh_size, t, bc, material),
            limits["line_width_mm"] or limits["nozzle_mm"],
            wall_mm,
            safety_factor or _load_json(materials_path).get("default_safety_factor", 2.0),
        )
        if found.get("status") == "skipped":
            return found
        found.pop("status")
        result["required_thickness"] = found
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("step", help="Part's exported STEP file")
    parser.add_argument("--plan", required=True, help="Path to BUILD_PLAN.json")
    parser.add_argument("--part", required=True, help="Part id within the plan")
    parser.add_argument(
        "--mesh-size",
        type=float,
        required=True,
        help="Target tet edge length (mm), gmsh Mesh.MeshSizeMax. No default -- "
        "convergence must be an author decision, not a heuristic (see the "
        "fem-stress-advisor design doc).",
    )
    parser.add_argument(
        "--required-thickness",
        action="store_true",
        help="Also search for the smallest uniform hull thickness (whole wall loops) that "
        "passes fi_p99 <= 1/safety_factor in the best orientation. Re-meshes 2-8 times.",
    )
    parser.add_argument(
        "--safety-factor",
        type=float,
        help="Overrides material_properties.json default_safety_factor for the search.",
    )
    args = parser.parse_args()

    plan = _load_json(args.plan)
    result = run_fem_check(
        args.step,
        plan,
        args.part,
        args.mesh_size,
        plan_path=args.plan,
        required_thickness=args.required_thickness,
        safety_factor=args.safety_factor,
    )
    print(json.dumps(result, indent=2))
    sys.exit(0)


if __name__ == "__main__":
    from log import timed_cli

    timed_cli("fem_check", main)
