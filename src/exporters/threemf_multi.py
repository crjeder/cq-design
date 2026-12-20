"""Multi-object 3MF writer: one named <object> per union, with plate metadata.

CadQuery's built-in `ThreeMFWriter` emits one object per sub-shape but bundles them
into a single unnamed component and drops any per-union identity. This writer keeps
each union as a separately named, separately built object carrying its plate id as
object-level metadata, and also emits `Metadata/model_settings.config` in Bambu
Studio / OrcaSlicer's proprietary multi-plate schema (`<plate>` / `<model_instance>`
elements keyed by object id) so those slicers auto-distribute objects across
separate build plates on import, instead of stacking every union onto plate 1.

The package follows the 3MF Core, Production and Materials specs (see
`validate_3mf`, run on every written file). Each object's mesh is written relative to
its own minimum corner and that corner is the build item's `transform`, so the
assembled pose the caller bakes into each shape is reproduced exactly.
"""

import datetime
import re
import uuid
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from typing import Any
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

_CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
_REL_3DMODEL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"

# Bambu/OrcaSlicer's importer (bbs_3mf.cpp) only sets its internal m_is_bbl_3mf flag --
# and therefore only honors Metadata/model_settings.config's plate and extruder
# assignments -- when the model's top-level Application metadata starts with a known
# prefix: OrcaSlicer accepts "BambuStudio-" or "OrcaSlicer-", Snapmaker Orca only
# "BambuStudio-" or "Snapmaker_Orca-". Without it, the file is treated as a "3rd party"
# 3MF: the config is parsed but never applied, so every object lands on plate 1. The
# version is a released Bambu Studio at or below 2.3.2, which Orca's loader treats as a
# compatible older project (no newer-version warning).
_GENERATOR_APPLICATION = "BambuStudio-01.10.00.00"
_PRODUCTION_NS = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"

_RELS = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    f'<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="{_REL_3DMODEL}"/>'
    "</Relationships>"
)

_CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'  # noqa: E501
    '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'  # noqa: E501
    '<Default Extension="config" ContentType="application/xml"/>'
    "</Types>"
)


def _weld(verts: list, tris: list) -> tuple[np.ndarray, np.ndarray]:
    """Merge coincident tessellation vertices and remap triangle indices.

    OCC tessellates each face independently and does not share vertices across
    face seams, so a shared edge gets two distinct index pairs. Written verbatim
    to 3MF (an index-based format) those seam edges are used by only one triangle
    each and slicers report them as non-manifold. STL hides this (no shared
    vertices at all); 3MF does not. Welding by position (rounded to 6 decimals)
    restores a single shared index per physical vertex so every interior edge is
    used twice. Vertices keep first-seen order and their original coordinates.
    """
    pts = np.array([v.toTuple() for v in verts], dtype=float).reshape(-1, 3)
    _, first, inverse = np.unique(np.round(pts, 6), axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first)  # unique ids sorted by first occurrence
    rank = np.empty_like(order)
    rank[order] = np.arange(len(order))
    out_tris = rank[inverse.ravel()][np.array(tris, dtype=int).reshape(-1, 3)]
    return pts[first[order]], out_tris


_UUID_NS = uuid.uuid5(uuid.NAMESPACE_URL, "cq-design/3mf")
# Display-only colours for filament slots (Core 5.1: displaycolor never drives the print).
_SLOT_COLORS = (
    "#E0E0E0",
    "#2B2B2B",
    "#D03030",
    "#2E64C8",
    "#30A050",
    "#E8C020",
    "#E07820",
    "#8040A0",
)


class ThreeMFConformanceError(ValueError):
    """A 3MF rule the exporter must not violate; `rule` is a stable slug."""

    def __init__(self, rule: str, obj: str, detail: str = "") -> None:
        self.rule = rule
        self.detail = detail
        super().__init__(f"3MF rule '{rule}' violated by {obj}" + (f": {detail}" if detail else ""))


def _uuid(kind: str, key: str) -> str:
    """Deterministic RFC 4122 UUID so rebuilding unchanged input is byte-stable."""
    return str(uuid.uuid5(_UUID_NS, f"{kind}/{key}"))


def _num(v: float) -> str:
    """Plain decimal (no exponent, no '-0'), matching the spec's ST_Number."""
    text = f"{float(v) + 0.0:.6f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def _clean(verts: np.ndarray, tris: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Drop triangles whose indices collapsed under welding, then unused vertices."""
    keep = (tris[:, 0] != tris[:, 1]) & (tris[:, 1] != tris[:, 2]) & (tris[:, 0] != tris[:, 2])
    tris = tris[keep]
    used, inverse = np.unique(tris, return_inverse=True)
    return verts[used], inverse.reshape(-1, 3)


def mesh_problems(verts: np.ndarray, tris: np.ndarray) -> list[tuple[str, str]]:
    """Core 4.1 rules for a `model` mesh as (rule, detail); empty when conforming."""
    if len(tris) < 4:
        return [("mesh-triangle-count", f"{len(tris)} triangles, need at least 4")]
    problems = []
    if (
        (tris[:, 0] == tris[:, 1]).any()
        or (tris[:, 1] == tris[:, 2]).any()
        or (tris[:, 0] == tris[:, 2]).any()
    ):
        problems.append(("mesh-index-distinct", "a triangle repeats a vertex index"))
    n = len(verts)
    edges = tris[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2).astype(np.int64)
    keys = edges[:, 0] * n + edges[:, 1]
    reverse = edges[:, 1] * n + edges[:, 0]
    if len(np.unique(keys)) != len(keys) or not np.isin(reverse, keys).all():
        problems.append(
            ("mesh-edge-manifold", "edge not shared by exactly two oppositely oriented triangles")
        )
    a, b, c = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    volume = float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)
    if volume <= 0:
        problems.append(("mesh-volume", f"signed volume {volume:.6g} is not positive"))
    return problems


def _tessellate(shape: Any, name: str, tolerance: float, angular_tolerance: float):
    """Weld, clean and check one body's tessellation; raises on a rule violation."""
    verts, tris = shape.tessellate(tolerance, angular_tolerance)
    verts, tris = _clean(*_weld(verts, tris))
    for rule, detail in mesh_problems(verts, tris):
        raise ThreeMFConformanceError(rule, name, detail)
    return verts, tris


def _mesh_xml(verts: np.ndarray, tris: np.ndarray) -> str:
    vertex_xml = "".join(
        f'<vertex x="{_num(x)}" y="{_num(y)}" z="{_num(z)}"/>' for x, y, z in verts.tolist()
    )
    tri_xml = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris.tolist())
    return f"<vertices>{vertex_xml}</vertices><triangles>{tri_xml}</triangles>"


def _add_object(
    resources: ET.Element,
    fragments: dict[str, str],
    obj_id: str,
    name: str,
    mesh: tuple[np.ndarray, np.ndarray],
    material: tuple[str, int] | None = None,
) -> None:
    """Append one named mesh <object>; the mesh body is spliced in by `_write_zip`.

    `material` is (basematerials group id, pindex). Bodies are pre-serialised into
    `fragments` to avoid one Element per vertex/triangle.
    """
    obj = ET.SubElement(
        resources,
        "object",
        {
            "id": obj_id,
            "name": name,
            "type": "model",
            "p:UUID": _uuid("object", f"{obj_id}/{name}"),
        },
    )
    if material is not None:
        obj.set("pid", material[0])
        obj.set("pindex", str(material[1]))
    token = f"@@MESH{obj_id}@@"
    ET.SubElement(obj, "mesh").text = token
    fragments[token] = _mesh_xml(*mesh)


def _base_materials(resources: ET.Element, group_id: str, slots: list[int]) -> None:
    group = ET.SubElement(resources, "basematerials", id=group_id)
    for slot in slots:
        ET.SubElement(
            group,
            "base",
            name=f"Filament {slot}",
            displaycolor=_SLOT_COLORS[(slot - 1) % len(_SLOT_COLORS)],
        )


def _model_settings_config(
    plate_assignments: list[tuple[str, str]],
    object_parts: dict[str, tuple[str, list[tuple[str, str, int | None]]]] | None = None,
) -> bytes:
    """Build `Metadata/model_settings.config` assigning objects to slicer plates.

    Matches Bambu Studio / OrcaSlicer's proprietary 3MF plate schema (reverse
    engineered from `bbs_3mf.cpp` in the BambuStudio source): a `<plate>` per
    distinct plate id, each carrying a `plater_id` (1-based, in first-seen order)
    and one `<model_instance>` per object assigned to it, referencing the same
    numeric `object_id` used for that object's `<object id="...">` in
    `3D/3dmodel.model`. `instance_id` is always `0` (we never emit more than one
    instance of an object).

    `object_parts` maps a component object's id to `(name, [(sub_id, part_name,
    filament), ...])`. Each becomes an `<object>` with one `<part>` per component; the
    importer builds the object's volumes from exactly these parts, so every component
    must be listed. A part's `extruder` overrides the object's, which is the first
    member's filament (the importer drops a single volume's own extruder and reads the
    object's). A `None` filament writes no `extruder` key.

    Args:
        plate_assignments: list of (object_id, plate_id) in object order.
    """
    plate_order: list[str] = []
    for _obj_id, plate in plate_assignments:
        if plate not in plate_order:
            plate_order.append(plate)

    config = ET.Element("config")
    for obj_id, (name, parts) in (object_parts or {}).items():
        obj_el = ET.SubElement(config, "object", id=obj_id)
        ET.SubElement(obj_el, "metadata", key="name", value=name)
        first = next((f for _sub, _name, f in parts if f is not None), None)
        if first is not None:
            ET.SubElement(obj_el, "metadata", key="extruder", value=str(first))
        for sub_id, part_name, filament in parts:
            part_el = ET.SubElement(obj_el, "part", id=sub_id, subtype="normal_part")
            ET.SubElement(part_el, "metadata", key="name", value=part_name)
            if filament is not None:
                ET.SubElement(part_el, "metadata", key="extruder", value=str(filament))
    for plate_index, plate in enumerate(plate_order, start=1):
        plate_el = ET.SubElement(config, "plate")
        ET.SubElement(plate_el, "metadata", key="plater_id", value=str(plate_index))
        ET.SubElement(plate_el, "metadata", key="plater_name", value=plate)
        ET.SubElement(plate_el, "metadata", key="locked", value="false")
        for obj_id, obj_plate in plate_assignments:
            if obj_plate != plate:
                continue
            instance = ET.SubElement(plate_el, "model_instance")
            ET.SubElement(instance, "metadata", key="object_id", value=obj_id)
            ET.SubElement(instance, "metadata", key="instance_id", value="0")
            ET.SubElement(instance, "metadata", key="identify_id", value=obj_id)
    return ET.tostring(config, xml_declaration=True, encoding="utf-8")


def _object_meshes(
    objects: Sequence[tuple[str, str, Sequence[tuple[str, Any, int | None]]]],
    tolerance: float | None,
    angular_tolerance: float | None,
) -> list[tuple[np.ndarray, list[tuple[str, np.ndarray, np.ndarray, int | None]]]]:
    """Tessellate every body; per object return (origin, bodies relative to origin)."""
    import mesh_io

    if tolerance is None:
        tolerance = mesh_io.EXPORT_TESSELLATION_TOLERANCE_MM
    if angular_tolerance is None:
        angular_tolerance = mesh_io.EXPORT_TESSELLATION_ANGULAR_TOLERANCE_DEG
    meshes = []
    for _name, _plate, bodies in objects:
        parts = [
            (bn, *_tessellate(sh, bn, tolerance, angular_tolerance), fil) for bn, sh, fil in bodies
        ]
        origin = np.round(np.min([p[1].min(axis=0) for p in parts], axis=0), 6)
        meshes.append((origin, [(bn, v - origin, t, fil) for bn, v, t, fil in parts]))
    return meshes


def _write_model(
    objects: Sequence[tuple[str, str, Sequence[tuple[str, Any, int | None]]]],
    path: str,
    tolerance: float | None,
    angular_tolerance: float | None,
    bambu: bool,
    title: str,
) -> int:
    """Shared body of the 3MF writers; see `write_named_3mf` for the layout.

    Each object's meshes are written relative to the object's own minimum corner, and
    that corner is the build item's `transform` (Core 3.3, 3.4.3.1). `bambu` adds the
    slicer identification and `Metadata/model_settings.config`.
    """
    meshes = _object_meshes(objects, tolerance, angular_tolerance)
    slots = sorted({fil for _o, parts in meshes for *_x, fil in parts if fil is not None})
    plain = [len(parts) == 1 and parts[0][3] is None for _o, parts in meshes]
    ids_used = sum(1 if p else len(parts) + 1 for p, (_o, parts) in zip(plain, meshes, strict=True))
    group_id = str(ids_used + 1)
    material = {slot: (group_id, i) for i, slot in enumerate(slots)}

    model = ET.Element(
        "model",
        {"unit": "millimeter", "xml:lang": "en-US", "xmlns": _CORE, "xmlns:p": _PRODUCTION_NS},
    )
    ET.SubElement(model, "metadata", name="Title").text = title
    ET.SubElement(model, "metadata", name="CreationDate").text = datetime.date.today().isoformat()
    if bambu:
        ET.SubElement(model, "metadata", name="Application").text = _GENERATOR_APPLICATION
    resources = ET.SubElement(model, "resources")
    if slots:
        _base_materials(resources, group_id, slots)
    build = ET.SubElement(model, "build", {"p:UUID": _uuid("build", title)})

    plate_assignments: list[tuple[str, str]] = []
    object_parts: dict[str, tuple[str, list[tuple[str, str, int | None]]]] = {}
    sub_models: dict[str, ET.Element] = {}
    fragments: dict[str, str] = {}
    next_id = 1
    for (name, plate, _bodies), (origin, parts), is_plain in zip(
        objects, meshes, plain, strict=True
    ):
        if is_plain:
            obj_id = str(next_id)
            next_id += 1
            _add_object(resources, fragments, obj_id, name, parts[0][1:3])
        else:
            listed = []
            for body_name, verts, tris, filament in parts:
                sub_id = str(next_id)
                next_id += 1
                sub_model = ET.Element(
                    "model", {"unit": "millimeter", "xmlns": _CORE, "xmlns:p": _PRODUCTION_NS}
                )
                sub_resources = ET.SubElement(sub_model, "resources")
                if slots:
                    _base_materials(sub_resources, group_id, slots)
                _add_object(
                    sub_resources,
                    fragments,
                    sub_id,
                    body_name,
                    (verts, tris),
                    material.get(filament) if filament is not None else None,
                )
                ET.SubElement(sub_model, "build")
                sub_models[f"/3D/Objects/object_{sub_id}.model"] = sub_model
                listed.append((sub_id, body_name, filament))
            obj_id = str(next_id)
            next_id += 1
            obj = ET.SubElement(
                resources,
                "object",
                {
                    "id": obj_id,
                    "name": name,
                    "type": "model",
                    "p:UUID": _uuid("object", f"{obj_id}/{name}"),
                },
            )
            components = ET.SubElement(obj, "components")
            for sub_id, body_name, _filament in listed:
                ET.SubElement(
                    components,
                    "component",
                    {
                        "p:path": f"/3D/Objects/object_{sub_id}.model",
                        "objectid": sub_id,
                        "p:UUID": _uuid("component", f"{obj_id}/{sub_id}/{body_name}"),
                    },
                )
            object_parts[obj_id] = (name, listed)
        ox, oy, oz = (_num(c) for c in origin)
        ET.SubElement(
            build,
            "item",
            {
                "objectid": obj_id,
                "transform": f"1 0 0 0 1 0 0 0 1 {ox} {oy} {oz}",
                "p:UUID": _uuid("item", f"{obj_id}/{name}"),
            },
        )
        plate_assignments.append((obj_id, plate))

    if sub_models:
        model.set("requiredextensions", "p")
    extra_files = (
        {"Metadata/model_settings.config": _model_settings_config(plate_assignments, object_parts)}
        if bambu
        else {}
    )
    _write_zip(model, path, fragments, extra_files, sub_models)
    errors = validate_3mf(path)
    if errors:
        rule, obj_name, detail = errors[0]
        raise ThreeMFConformanceError(rule, obj_name, detail)
    return 0


def write_named_3mf(
    objects: Sequence[tuple[str, str, Sequence[tuple[str, Any, int | None]]]],
    path: str,
    tolerance: float | None = None,
    angular_tolerance: float | None = None,
    title: str = "model",
) -> int:
    """Write a 3MF with one named object per entry, grouped onto slicer plates.

    An object with one body and no filament is an inline mesh. Any other object (several
    bodies, or a filament slot) uses the Bambu project layout: each body's mesh in its own
    `3D/Objects/object_<id>.model` (3MF production extension, `p:path`), a root object of
    `<components>`, and a per-part `extruder` in `Metadata/model_settings.config`. The
    package is re-read and checked against the 3MF rules (`validate_3mf`) before returning.

    Args:
        objects: list of (object_name, plate_id, bodies), each body a
            (body_name, cq_shape, filament or None), all in the same pose
        path: output .3mf path
        tolerance: linear tessellation tolerance in mm; defaults to
            `mesh_io.EXPORT_TESSELLATION_TOLERANCE_MM`
        angular_tolerance: angular tessellation tolerance in degrees; defaults to
            `mesh_io.EXPORT_TESSELLATION_ANGULAR_TOLERANCE_DEG`
        title: the model's `Title` metadata

    Returns the non-manifold edge count, always 0: a non-conforming mesh raises
    `ThreeMFConformanceError` instead.
    """
    return _write_model(objects, path, tolerance, angular_tolerance, True, title)


def write_single_3mf(
    shape: Any,
    path: str,
    name: str = "model",
    tolerance: float | None = None,
    angular_tolerance: float | None = None,
) -> int:
    """Write a single-object 3MF (no plate metadata, no slicer tags) with welded vertices.

    Used by the generic 3MF exporter. CadQuery's native ThreeMFWriter emits the
    raw per-face tessellation without welding, which slicers flag as non-manifold;
    this path welds first (see `_weld`). Returns 0 or raises like `write_named_3mf`.
    """
    return _write_model(
        [(name, "", [(name, shape, None)])], path, tolerance, angular_tolerance, False, name
    )


def _write_zip(
    model: ET.Element,
    path: str,
    fragments: dict[str, str],
    extra_files: dict[str, bytes] | None = None,
    sub_models: dict[str, ET.Element] | None = None,
) -> None:
    """Pack a model element into a minimal 3MF OPC container.

    `fragments` maps each mesh placeholder token to its pre-serialised body.

    `extra_files` are additional zip entries (e.g. `Metadata/model_settings.config`)
    written verbatim; BambuStudio/OrcaSlicer locate their proprietary metadata files
    by fixed path during zip iteration, not via OPC relationships, so no `.rels` or
    `[Content_Types].xml` entry is required for them.

    `sub_models` maps a `/3D/Objects/...` part path to its model element. The importer
    discovers them only through `3D/_rels/3dmodel.model.rels`, whose targets must equal
    the components' `p:path` exactly.
    """

    def _serialize(element: ET.Element) -> bytes:
        text = ET.tostring(element, xml_declaration=True, encoding="utf-8").decode("utf-8")
        for token, body in fragments.items():
            if token in text:
                text = text.replace(token, body)
        return text.encode("utf-8")

    with ZipFile(path, "w", ZIP_DEFLATED) as zf:
        zf.writestr("_rels/.rels", _RELS)
        zf.writestr("[Content_Types].xml", _CONTENT_TYPES)
        zf.writestr("3D/3dmodel.model", _serialize(model))
        if sub_models:
            rels = "".join(
                f'<Relationship Target="{target}" Id="rel{i}" Type="{_REL_3DMODEL}"/>'
                for i, target in enumerate(sub_models, start=1)
            )
            zf.writestr(
                "3D/_rels/3dmodel.model.rels",
                '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns='
                f'"http://schemas.openxmlformats.org/package/2006/relationships">{rels}'
                "</Relationships>",
            )
            for target, element in sub_models.items():
                zf.writestr(target.lstrip("/"), _serialize(element))
        for name, data in (extra_files or {}).items():
            zf.writestr(name, data)


def count_nonmanifold_edges(path: str) -> int:
    """Count edges used by other than exactly two triangles, by raw vertex index.

    Loads the mesh *without* vertex welding (`process=False`) so the index
    topology a slicer sees is checked, not trimesh's auto-repaired copy. Returns
    0 for a closed manifold mesh. Requires trimesh + numpy.
    """
    import trimesh

    import mesh_io

    mesh = trimesh.load(path, force="mesh", process=False)
    assert isinstance(mesh, trimesh.Trimesh)  # force="mesh" guarantees a single mesh
    return mesh_io.nonmanifold_edge_count(mesh)


_CORE_METADATA = {
    "Title",
    "Designer",
    "Description",
    "Copyright",
    "LicenseTerms",
    "Rating",
    "CreationDate",
    "ModificationDate",
    # Not Core-defined, but slicers match it by literal name (see _GENERATOR_APPLICATION).
    "Application",
}


def _mesh_arrays(mesh: ET.Element) -> tuple[np.ndarray, np.ndarray]:
    ns = "{" + _CORE + "}"
    vertices = mesh.find(ns + "vertices")
    triangles = mesh.find(ns + "triangles")
    verts = np.array(
        [[float(v.get(a, "nan")) for a in "xyz"] for v in vertices if v.tag == ns + "vertex"]
        if vertices is not None
        else [],
        dtype=float,
    ).reshape(-1, 3)
    tris = np.array(
        [[int(t.get(a, -1)) for a in ("v1", "v2", "v3")] for t in triangles]
        if triangles is not None
        else [],
        dtype=np.int64,
    ).reshape(-1, 3)
    return verts, tris


def _check_model_part(name: str, text: str, is_root: bool) -> list[tuple[str, str, str]]:  # noqa: C901, PLR0912
    """Rules for one model part (Core 3.4, 4, 5 and Production 3)."""
    errors: list[tuple[str, str, str]] = []
    ns = "{" + _CORE + "}"
    pu = "{" + _PRODUCTION_NS + "}UUID"
    root = ET.fromstring(text)
    if re.search(r'\b[xyz]="[^"]*[eE]', text):
        errors.append(("number-format", name, "coordinate written with an exponent"))
    seen_meta: set[str] = set()
    for meta in root.findall(ns + "metadata"):
        meta_name = meta.get("name", "")
        if meta_name in seen_meta:
            errors.append(("metadata-duplicate", name, meta_name))
        seen_meta.add(meta_name)
        if ":" not in meta_name and meta_name not in _CORE_METADATA:
            errors.append(("metadata-name", name, meta_name))
    resources = root.find(ns + "resources")
    build = root.find(ns + "build")
    objects = (
        {o.get("id"): o for o in resources.findall(ns + "object")} if resources is not None else {}
    )
    groups = (
        {g.get("id"): len(g) for g in resources.findall(ns + "basematerials")}
        if resources is not None
        else {}
    )
    uuids: list[str] = []
    declared_p = "xmlns:p=" in text
    if build is None:
        errors.append(("model-build", name, "missing <build>"))
    elif not is_root and len(build):
        errors.append(("production-build", name, "non-root model has build items"))
    elif declared_p and is_root and not build.get(pu):
        errors.append(("production-uuid", name, "<build> has no p:UUID"))
    for obj_id, obj in objects.items():
        label = f"{name}#{obj.get('name') or obj_id}"
        has_components = obj.find(ns + "components") is not None
        if has_components and (obj.get("pid") or obj.get("pindex")):
            errors.append(("material-component-object", label, "components object has pid/pindex"))
        if obj.get("pid") is not None:
            count = groups.get(obj.get("pid"))
            if count is None or int(obj.get("pindex", "0")) >= count:
                errors.append(("material-reference", label, "pid/pindex does not resolve"))
        if declared_p:
            if not obj.get(pu):
                errors.append(("production-uuid", label, "<object> has no p:UUID"))
            uuids.append(obj.get(pu, ""))
        for comp in obj.iter(ns + "component"):
            if declared_p and not comp.get(pu):
                errors.append(("production-uuid", label, "<component> has no p:UUID"))
            uuids.append(comp.get(pu, ""))
        mesh = obj.find(ns + "mesh")
        if mesh is not None and obj.get("type", "model") == "model":
            verts, tris = _mesh_arrays(mesh)
            errors += [(r, label, d) for r, d in mesh_problems(verts, tris)]
    for item in build if build is not None else []:
        if item.get("objectid") not in objects and is_root:
            errors.append(("build-item", name, f"unknown objectid {item.get('objectid')}"))
        if len(item.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0").split()) != 12:
            errors.append(("build-item", name, "transform needs 12 numbers"))
        if declared_p and not item.get(pu):
            errors.append(("production-uuid", name, "<item> has no p:UUID"))
        uuids.append(item.get(pu, ""))
    if build is not None and declared_p and is_root:
        uuids.append(build.get(pu, ""))
    for value in uuids:
        try:
            uuid.UUID(value)
        except ValueError:
            errors.append(("production-uuid", name, f"invalid UUID '{value}'"))
    return errors


def validate_3mf(path: str) -> list[tuple[str, str, str]]:
    """Re-read a 3MF package and return (rule, object, detail) for each violation.

    Checks OPC content types and relationships, metadata naming, mesh validity,
    Production UUIDs, base-material references and build items (see the
    3mf-spec-conformance spec). An empty list means the package conforms.
    """
    errors: list[tuple[str, str, str]] = []
    with ZipFile(path) as zf:
        names = zf.namelist()
        types = ET.fromstring(zf.read("[Content_Types].xml"))
        ct = "{http://schemas.openxmlformats.org/package/2006/content-types}"
        defaults = {d.get("Extension", "").lower() for d in types.findall(ct + "Default")}
        overrides = {o.get("PartName") for o in types.findall(ct + "Override")}
        for name in names:
            ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
            if (
                name != "[Content_Types].xml"
                and ext not in defaults
                and "/" + name not in overrides
            ):
                errors.append(("opc-content-type", name, "no content type declared"))
        rel = "{http://schemas.openxmlformats.org/package/2006/relationships}"
        root_rels = [
            r.get("Target")
            for r in ET.fromstring(zf.read("_rels/.rels")).findall(rel + "Relationship")
        ]
        if root_rels != ["/3D/3dmodel.model"]:
            errors.append(("opc-relationship", "_rels/.rels", f"root relationships {root_rels}"))
        if "3D/3dmodel.model" not in names:
            return [*errors, ("opc-relationship", "3D/3dmodel.model", "start part missing")]
        errors += _check_model_part("3D/3dmodel.model", zf.read("3D/3dmodel.model").decode(), True)
        sub_rels = (
            [
                r.get("Target")
                for r in ET.fromstring(zf.read("3D/_rels/3dmodel.model.rels")).findall(
                    rel + "Relationship"
                )
            ]
            if "3D/_rels/3dmodel.model.rels" in names
            else []
        )
        for name in names:
            if name.startswith("3D/Objects/") and name.endswith(".model"):
                if "/" + name not in sub_rels:
                    errors.append(("opc-relationship", name, "sub-model has no relationship"))
                errors += _check_model_part(name, zf.read(name).decode(), False)
    return errors
