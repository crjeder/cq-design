"""Diff two watertight STL files: JSON summary plus an optional 3D face-coloured diff.

B's own faces are red where B lost volume against A, green where it gained volume, gray
where nothing changed; `--png` draws them beside A, `--glb` saves them as a 3D file.
Inputs are assumed to share a frame; there is no alignment.
"""

import argparse
import json
import sys
from typing import Any

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
from trimesh.graph import connected_component_labels
from trimesh.proximity import closest_point
from trimesh.visual import TextureVisuals
from trimesh.visual.material import PBRMaterial

import zbuffer
from mesh_io import load_mesh

UNCHANGED, LOWERED, RAISED = 0, 1, 2
_NAMES = ("unchanged", "lowered", "raised")
_COLORS = np.array([(0.72, 0.72, 0.72), (0.85, 0.15, 0.15), (0.15, 0.7, 0.25)])
FACE_TOL_MM = 0.05  # tessellation tolerance: closer than this is re-meshing noise
_PANEL = 420
_TITLE_H = 26
_BG = (232, 232, 236)
_EDGE = 40
_HIDDEN_ALPHA = 0.4
# Opposite directions: together they show all six sides of a box.
_VIEWS = ((25, -60, "seen from South-East, above"), (-25, 120, "seen from North-West, below"))


def _err(kind, message, hint):
    return {"type": kind, "message": message, "hint": hint}


def _boolean(op, a, b):
    """Boolean of two meshes; None when the result is empty."""
    r = trimesh.boolean.boolean_manifold([a, b], operation=op)
    return r if len(r.faces) else None


def _vol(m):
    return 0.0 if m is None else abs(float(m.volume))


def _face_keys(mesh):
    """One hashable key per face, equal for faces with the same three corners."""
    tri = np.round(mesh.triangles, 4) + 0.0  # + 0.0 folds -0.0 into 0.0
    order = np.lexsort((tri[..., 2], tri[..., 1], tri[..., 0]), axis=1)
    return [row.tobytes() for row in np.take_along_axis(tri, order[..., None], 1).reshape(-1, 9)]


def _off_surface(mesh, other):
    """Per face of mesh: True when its centroid is over FACE_TOL_MM from other's surface.

    Faces that other also has are on it by definition; skipping them keeps the distance
    queries to the changed area.
    """
    known = set(_face_keys(other))
    todo = np.array([key not in known for key in _face_keys(mesh)])
    off = np.zeros(len(todo), dtype=bool)
    if todo.any():
        off[todo] = closest_point(other, mesh.triangles_center[todo])[1] > FACE_TOL_MM
    return off


def classify_faces(parts, a, b):
    """B's surface, split along A's, as (mesh, class per face: UNCHANGED, LOWERED, RAISED).

    `common` and `only_b` carry B's surface already cut where A crosses it: a face of
    `common` off A runs through A's former inside, a face of `only_b` off A is new.
    """
    meshes, classes = [], []
    for name, changed in (("common", LOWERED), ("only_b", RAISED)):
        m = parts[name]
        if m is None:
            continue
        on_b = ~_off_surface(m, b)
        meshes.append(trimesh.Trimesh(m.vertices, m.faces[on_b], process=False))
        classes.append(np.where(_off_surface(m, a), changed, UNCHANGED)[on_b])
    return trimesh.util.concatenate(meshes), np.concatenate(classes)


def _vanished(only_a, b):
    """True when a removed body left no face on B (a separate body that is gone)."""
    if only_a is None:
        return False
    labels = connected_component_labels(only_a.face_adjacency, node_count=len(only_a.faces))
    touching = set(labels[~_off_surface(only_a, b)])
    return bool(set(labels) - touching)


def _panel(mesh, classes, view, verts):
    """One view framed on `verts`; coloured faces hidden behind others show through, paler."""
    elev, azim = view[:2]
    c, r, u = zbuffer.camera_axes(elev, azim)
    light = c + 0.5 * u - 0.4 * r
    lit = mesh.face_normals @ (light / np.linalg.norm(light))
    project = zbuffer.make_camera(verts, elev, azim, _PANEL, _PANEL)

    def draw(faces, shade):
        colors = _COLORS[classes[faces]] * (0.45 + 0.55 * shade[faces])[:, None]
        return zbuffer.rasterize_with_depth(
            mesh.triangles[faces], colors, project, _PANEL, _PANEL, _BG
        )

    # Back faces are culled: coincident faces of the split surface would tie in depth.
    img, depth = draw(mesh.face_normals @ c > 1e-9, np.clip(lit, 0, 1))
    img[zbuffer.edge_mask(depth)] = _EDGE
    if (classes != UNCHANGED).any():
        img2, depth2 = draw(classes != UNCHANGED, np.abs(lit))
        hidden = np.isfinite(depth2) & (depth2 < depth - FACE_TOL_MM)
        img[hidden] = ((1 - _HIDDEN_ALPHA) * img[hidden] + _HIDDEN_ALPHA * img2[hidden]).astype(
            np.uint8
        )
    return img


def _caption(out, classes, vanished):
    """Caption lines for a finished comparison."""
    lines = [
        "Red: the part lost volume here. Green: it gained volume here. "
        "Pale: the changed face is behind the part.",
        f"Removed {out['only_a_volume']:.1f} mm3, added {out['only_b_volume']:.1f} mm3.",
    ]
    delta = np.array(out["bbox_delta"])
    size = [
        f"{axis} {d:+.2f} mm"
        for axis, d in zip("XYZ", delta[1] - delta[0], strict=True)
        if abs(d) >= FACE_TOL_MM
    ]
    if size:
        lines[1] += f" Outer size: {', '.join(size)}."
    if vanished:
        lines.append("A separate body was removed; it is visible only in the Previous column.")
    elif out["identical"]:
        lines.append("No difference.")
    elif not (classes != UNCHANGED).any():
        lines.append(f"All differences are below {FACE_TOL_MM} mm (re-meshing only).")
    return lines


def _render_png(columns, caption, path):
    """Write the sheet: one row per view, one column per (title, mesh, classes, framed vertices)."""
    font = ImageFont.load_default(size=14)
    row_h = _TITLE_H + _PANEL
    width = _PANEL * len(columns)
    draw = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines = []
    for text in caption:
        line = ""
        for word in text.split():
            longer = f"{line} {word}".strip()
            if line and draw.textlength(longer, font=font) > width - 16:
                lines.append(line)
                longer = word
            line = longer
        lines.append(line)
    sheet = Image.new("RGB", (width, row_h * len(_VIEWS) + 20 * len(lines) + 12), "white")
    draw = ImageDraw.Draw(sheet)
    for row, view in enumerate(_VIEWS):
        for col, (title, mesh, classes, verts) in enumerate(columns):
            at = (col * _PANEL, row * row_h)
            draw.text((at[0] + 8, at[1] + 5), f"{title}, {view[2]}", fill="black", font=font)
            panel = Image.fromarray(_panel(mesh, classes, view, verts))
            sheet.paste(panel, (at[0], at[1] + _TITLE_H))
    for k, line in enumerate(lines):
        draw.text((8, row_h * len(_VIEWS) + 6 + 20 * k), line, fill="black", font=font)
    sheet.save(path)


def _plain(mesh):
    return np.full(len(mesh.faces), UNCHANGED)


def _render_uncoloured(a, b, reason, path):
    both = np.vstack([a.vertices, b.vertices])
    columns = [("Previous", a, _plain(a), both), ("New", b, _plain(b), both)]
    _render_png(columns, [f"The change could not be measured: {reason}."], path)


def _render_diff(a, b, surface, classes, caption, path):
    both = np.vstack([a.vertices, b.vertices])
    columns = [("Previous", a, _plain(a), both), ("New", surface, classes, both)]
    changed = surface.triangles[classes != UNCHANGED].reshape(-1, 3)
    if len(changed):
        lo, hi = changed.min(axis=0), changed.max(axis=0)
        pad = 0.2 * np.linalg.norm(hi - lo)  # some surroundings, but never beyond the part
        frame = [np.maximum(lo - pad, both.min(axis=0)), np.minimum(hi + pad, both.max(axis=0))]
        columns.append(("Close-up", surface, classes, trimesh.bounds.corners(frame)))
    _render_png(columns, caption, path)


def _write_glb(surface, classes, path):
    """Save the surface as one mesh per class with a flat-coloured, non-metallic material."""
    scene = trimesh.Scene()
    for cls in np.unique(classes):
        m = trimesh.Trimesh(surface.vertices, surface.faces[classes == cls], process=False)
        m.remove_unreferenced_vertices()
        rgba = [round(255 * v**2.2) for v in _COLORS[cls]] + [255]  # glTF wants linear RGB
        material = PBRMaterial(
            name=_NAMES[cls],
            baseColorFactor=rgba,
            metallicFactor=0.0,
            roughnessFactor=0.8,
            doubleSided=True,
        )
        m.visual = TextureVisuals(material=material)
        # glTF is Y-up: turn +Z up so the part does not lie on its back.
        m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
        scene.add_geometry(m, node_name=_NAMES[cls], geom_name=_NAMES[cls])
    scene.export(path, file_type="glb")


def _outside_volume(parts, region):
    """Volume of the only-A and only-B material outside the region box."""
    lo, hi = np.array(region[:3], float), np.array(region[3:], float)
    box = trimesh.creation.box(bounds=[lo, hi])
    return sum(_vol(_boolean("difference", m, box)) if m is not None else 0.0 for m in parts)


def _region_fraction(a, region):
    lo = np.maximum(a.bounds[0], region[:3])
    hi = np.minimum(a.bounds[1], region[3:])
    return float(np.prod(np.clip(hi - lo, 0, None)) / np.prod(a.bounds[1] - a.bounds[0]))


def _load_pair(path_a, path_b, out):
    """Both meshes, or None with a load_failed error recorded."""
    meshes = []
    for p in (path_a, path_b):
        try:
            meshes.append(load_mesh(p))
        except ValueError as e:
            out["errors"].append(_err("load_failed", f"{p}: {e}", "Pass a valid STL file"))
            return None
    return meshes


def _split(a, b, paths, out):
    """The three boolean parts, or None with a typed error recorded."""
    for p, m in zip(paths, (a, b), strict=True):
        if not m.is_watertight:
            out["errors"].append(
                _err(
                    "not_watertight",
                    f"{p} is not watertight",
                    "Diff needs closed meshes; repair or re-export the STL",
                )
            )
            return None
    try:
        return {
            "common": _boolean("intersection", a, b),
            "only_a": _boolean("difference", a, b),
            "only_b": _boolean("difference", b, a),
        }
    except Exception as e:
        out["errors"].append(
            _err("boolean_failed", str(e), "Meshes may be degenerate or self-intersecting")
        )
        return None


def diff_models(
    path_a,
    path_b,
    png=None,
    tol=1e-6,
    region=None,
    expect_volume=None,
    outside_tol=0.005,
    glb=None,
):
    """Return the JSON-contract dict for the diff of two STL files.

    region = (xmin, ymin, zmin, xmax, ymax, zmax); expect_volume = (lo, hi) for only_b - only_a.
    png / glb are output paths. When the comparison fails, png still shows both models.
    """
    out: dict[str, Any] = {
        "success": False,
        "errors": [],
        "volume_a": None,
        "volume_b": None,
        "only_a_volume": None,
        "only_b_volume": None,
        "common_volume": None,
        "bbox_delta": None,
        "identical": None,
        "outside_volume": None,
        "changed_bbox": None,
        "volume_delta": None,
        "localized": None,
        "volume_in_range": None,
        "region_fraction": None,
        "png": None,
        "glb": None,
    }
    meshes = _load_pair(path_a, path_b, out)
    if meshes is None:
        return out
    a, b = meshes
    parts = _split(a, b, (path_a, path_b), out)
    if parts is None:
        if png:
            _render_uncoloured(a, b, out["errors"][-1]["type"], png)
            out["png"] = png
        return out
    out.update(
        volume_a=abs(float(a.volume)),
        volume_b=abs(float(b.volume)),
        only_a_volume=_vol(parts["only_a"]),
        only_b_volume=_vol(parts["only_b"]),
        common_volume=_vol(parts["common"]),
        bbox_delta=(b.bounds - a.bounds).round(6).tolist(),
    )
    total = out["volume_a"] + out["volume_b"]
    out["identical"] = out["only_a_volume"] + out["only_b_volume"] <= tol * total
    out["volume_delta"] = out["only_b_volume"] - out["only_a_volume"]
    changed = [m for m in (parts["only_a"], parts["only_b"]) if m is not None]
    if changed:
        bounds = np.array([m.bounds for m in changed])
        out["changed_bbox"] = [bounds[:, 0].min(axis=0).tolist(), bounds[:, 1].max(axis=0).tolist()]
    if region is not None:
        try:
            out["outside_volume"] = _outside_volume(changed, region)
        except Exception as e:
            out["errors"].append(_err("boolean_failed", str(e), "Region check failed"))
            return out
        out["localized"] = out["outside_volume"] <= outside_tol * out["volume_a"]
        out["region_fraction"] = _region_fraction(a, np.array(region, float))
    if expect_volume is not None:
        out["volume_in_range"] = expect_volume[0] <= out["volume_delta"] <= expect_volume[1]
    if png or glb:
        surface, classes = classify_faces(parts, a, b)
        if png:
            caption = _caption(out, classes, _vanished(parts["only_a"], b))
            _render_diff(a, b, surface, classes, caption, png)
            out["png"] = png
        if glb:
            _write_glb(surface, classes, glb)
            out["glb"] = glb
    out["success"] = True
    return out


def _floats(n):
    def parse(s):
        v = [float(x) for x in s.split(",")]
        if len(v) != n:
            raise argparse.ArgumentTypeError(f"expected {n} comma-separated numbers")
        return v

    return parse


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--png", help="write the picture: A, B with coloured faces, close-up")
    ap.add_argument("--glb", help="write B with coloured faces as a 3D file")
    ap.add_argument(
        "--tol", type=float, default=1e-6, help="relative volume tolerance for 'identical'"
    )
    ap.add_argument("--region", type=_floats(6), help="xmin,ymin,zmin,xmax,ymax,zmax of the edit")
    ap.add_argument("--expect-volume", type=_floats(2), help="LO,HI for only_b - only_a volume")
    ap.add_argument("--outside-tol", type=float, default=0.005, help="outside volume / volume_a")
    args = ap.parse_args()
    res = diff_models(
        args.a,
        args.b,
        args.png,
        args.tol,
        args.region,
        args.expect_volume,
        args.outside_tol,
        args.glb,
    )
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["success"] else 1)


if __name__ == "__main__":
    main()
