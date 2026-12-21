"""3MF package rules from the 3mf-spec-conformance spec."""

import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

import cadquery as cq
import numpy as np
import pytest

from exporters.threemf_multi import (
    ThreeMFConformanceError,
    _clean,
    mesh_problems,
    validate_3mf,
    write_named_3mf,
    write_single_3mf,
)

CORE = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
PROD = "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}"
MAT = "{http://schemas.microsoft.com/3dmanufacturing/material/2015/02}"


def _sample(tmp_path, name="m.3mf"):
    body = cq.Workplane("XY").box(20, 20, 4).translate((50, 60, 2)).val()
    ring = cq.Workplane("XY").box(20, 20, 2).translate((50, 60, 5)).val()
    cube = cq.Workplane("XY").box(10, 10, 10).translate((-30, 0, 5)).val()
    objects: list = [
        ("Knob", [("body", body, 1), ("ring", ring, 2)]),
        ("Cube", [("cube", cube, None)]),
    ]
    path = str(tmp_path / name)
    write_named_3mf(objects, path)
    return path


def _root(path):
    with zipfile.ZipFile(path) as zf:
        return ET.fromstring(zf.read("3D/3dmodel.model"))


def test_sample_validates(tmp_path):
    assert validate_3mf(_sample(tmp_path)) == []


def test_every_part_has_content_type_and_sub_models_not_roots(tmp_path):
    path = _sample(tmp_path)
    with zipfile.ZipFile(path) as zf:
        assert not [n for n in zf.namelist() if n.startswith("Metadata/")]
        assert "Objects" not in zf.read("_rels/.rels").decode()
        assert "object_1.model" in zf.read("3D/_rels/3dmodel.model.rels").decode()


def test_no_undefined_unprefixed_metadata(tmp_path):
    root = _root(_sample(tmp_path))
    names = [m.get("name") for m in root.iter(CORE + "metadata")]
    assert "plate" not in names and "Application" not in names
    assert {"Title", "CreationDate"} <= set(names)
    assert len(names) == len(set(names))


def test_item_transform_reproduces_pose_and_mesh_is_local(tmp_path):
    root = _root(_sample(tmp_path))
    items = {i.get("objectid"): i for i in root.iter(CORE + "item")}
    knob = next(o for o in root.iter(CORE + "object") if o.get("name") == "Knob")
    t = [float(v) for v in items[knob.get("id")].get("transform", "").split()]
    assert t[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1]
    assert t[9:] == pytest.approx([40, 50, 0], abs=1e-3)  # bbox min corner of body+ring
    cube = next(o for o in root.iter(CORE + "object") if o.get("name") == "Cube")
    verts = np.array([[float(v.get(a, "nan")) for a in "xyz"] for v in cube.iter(CORE + "vertex")])
    assert verts.min(axis=0).tolist() == [0, 0, 0]
    t = [float(v) for v in items[cube.get("id")].get("transform", "").split()]
    assert t[9:] == pytest.approx([-35, -5, 0], abs=1e-3)


def test_production_uuids_complete_and_rebuild_is_stable(tmp_path):
    a = _sample(tmp_path, "a.3mf")
    b = _sample(tmp_path, "b.3mf")
    root = _root(a)
    tagged = [*root.iter(CORE + "build"), *root.iter(CORE + "item"), *root.iter(CORE + "object")]
    tagged += list(root.iter(CORE + "component"))
    ids = [e.get(PROD + "UUID") for e in tagged]
    assert all(ids) and len(set(ids)) == len(ids)
    with zipfile.ZipFile(a) as za, zipfile.ZipFile(b) as zb:
        assert za.read("3D/3dmodel.model") == zb.read("3D/3dmodel.model")
        assert za.read("3D/Objects/object_1.model") == zb.read("3D/Objects/object_1.model")


def test_filament_slots_are_color_groups(tmp_path):
    path = _sample(tmp_path)
    root = _root(path)
    groups = list(root.iter(MAT + "colorgroup"))
    assert [len(g) for g in groups] == [1, 1]
    assert len({g[0].get("color") for g in groups}) == 2
    knob = next(o for o in root.iter(CORE + "object") if o.get("name") == "Knob")
    assert knob.get("pid") is None and knob.get("pindex") is None
    with zipfile.ZipFile(path) as zf:
        sub = ET.fromstring(zf.read("3D/Objects/object_2.model"))
    (obj,) = sub.iter(CORE + "object")
    assert (obj.get("pid"), obj.get("pindex")) == (groups[1].get("id"), "0")
    assert not list(root.iter(CORE + "basematerials"))


def test_no_materials_without_filament(tmp_path):
    path = str(tmp_path / "s.3mf")
    write_single_3mf(cq.Workplane("XY").box(5, 5, 5).val(), path)
    assert list(_root(path).iter(MAT + "colorgroup")) == []
    assert validate_3mf(path) == []


def test_numbers_have_no_exponent(tmp_path):
    shape = cq.Workplane("XY").box(10, 10, 10).translate((0.00001, 0, 5)).val()
    path = str(tmp_path / "t.3mf")
    write_single_3mf(shape, path)
    with zipfile.ZipFile(path) as zf:
        assert not re.search(
            r'\b(?:x|y|z|transform)="[^"]*[eE]', zf.read("3D/3dmodel.model").decode()
        )


CUBE_V = np.array([[x, y, z] for z in (0, 1) for y in (0, 1) for x in (0, 1)], dtype=float)
CUBE_T = np.array(
    [[0, 2, 1], [1, 2, 3], [4, 5, 6], [5, 7, 6], [0, 1, 4], [1, 5, 4],
     [2, 6, 3], [3, 6, 7], [0, 4, 2], [2, 4, 6], [1, 3, 5], [3, 7, 5]]
)  # fmt: skip


def test_valid_cube_has_no_problems():
    assert mesh_problems(CUBE_V, CUBE_T) == []


def test_inside_out_mesh_is_rejected():
    rules = [r for r, _ in mesh_problems(CUBE_V, CUBE_T[:, ::-1])]
    assert rules == ["mesh-volume"]


def test_collapsed_triangle_is_dropped_by_clean():
    tris = np.vstack([CUBE_T, [[0, 0, 1]]])
    verts, cleaned = _clean(CUBE_V, tris)
    assert len(cleaned) == 12 and mesh_problems(verts, cleaned) == []


def test_open_mesh_is_rejected():
    rules = [r for r, _ in mesh_problems(CUBE_V, CUBE_T[:-1])]
    assert "mesh-edge-manifold" in rules


def test_writer_raises_typed_error_for_inside_out_body(tmp_path, monkeypatch):
    shape = cq.Workplane("XY").box(5, 5, 5).val()
    cls: Any = type(shape)
    real = cls.tessellate

    def flipped(self, tol, ang=0.1):
        v, t = real(self, tol, ang)
        return v, [tuple(reversed(x)) for x in t]

    monkeypatch.setattr(cls, "tessellate", flipped)
    with pytest.raises(ThreeMFConformanceError) as exc:
        write_named_3mf([("Box", [("box", shape, None)])], str(tmp_path / "x.3mf"))
    assert exc.value.rule == "mesh-volume" and "box" in str(exc.value)


def test_validate_reports_corruption(tmp_path):
    path = _sample(tmp_path)
    broken = str(tmp_path / "broken.3mf")
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(broken, "w") as dst:
        for n in src.namelist():
            data = src.read(n)
            if n == "[Content_Types].xml":
                data = re.sub(rb'<Default Extension="model"[^>]*/>', b"", data)
            if n == "3D/3dmodel.model":
                data = data.replace(b'<metadata name="Title">', b'<metadata name="plate">')
            dst.writestr(n, data)
    rules = {r for r, _o, _d in validate_3mf(broken)}
    assert {"opc-content-type", "metadata-name"} <= rules


def test_inline_object_with_filament_has_pid(tmp_path):
    shape = cq.Workplane("XY").box(5, 5, 5).val()
    path = str(tmp_path / "f.3mf")
    write_named_3mf([("Cube", [("cube", shape, 3)])], path)
    root = _root(path)
    (group,) = root.iter(MAT + "colorgroup")
    (obj,) = root.iter(CORE + "object")
    assert (obj.get("pid"), obj.get("pindex")) == (group.get("id"), "0")
    assert list(root.iter(CORE + "components")) == []


def test_slicer_tag_and_metadata_part_are_reported(tmp_path):
    path = _sample(tmp_path)
    broken = str(tmp_path / "slicer.3mf")
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(broken, "w") as dst:
        for n in src.namelist():
            data = src.read(n)
            if n == "3D/3dmodel.model":
                data = data.replace(
                    b"<resources>",
                    b'<metadata name="Application">BambuStudio-2.0</metadata><resources>',
                    1,
                )
            dst.writestr(n, data)
        dst.writestr("Metadata/model_settings.config", b"<config/>")
    rules = [r for r, _o, _d in validate_3mf(broken)]
    assert rules.count("slicer-specific") >= 2


def test_four_10mm_cubes_with_different_colors(tmp_path):
    objects = [
        (
            f"Cube {slot}",
            [("cube", cq.Workplane("XY").box(10, 10, 10).translate((15 * slot, 0, 5)).val(), slot)],
        )
        for slot in (1, 2, 3, 4)
    ]
    path = str(tmp_path / "cubes.3mf")
    assert write_named_3mf(objects, path) == 0
    assert validate_3mf(path) == []

    root = _root(path)
    groups = list(root.iter(MAT + "colorgroup"))
    assert [len(g) for g in groups] == [1, 1, 1, 1]
    colors = [g[0].get("color") for g in groups]
    assert len(set(colors)) == 4

    cubes = list(root.iter(CORE + "object"))
    assert [o.get("name") for o in cubes] == [f"Cube {i}" for i in (1, 2, 3, 4)]
    assert [o.get("pid") for o in cubes] == [g.get("id") for g in groups]
    assert [o.get("pindex") for o in cubes] == ["0"] * 4
    for o in cubes:
        verts = np.array([[float(v.get(a, "nan")) for a in "xyz"] for v in o.iter(CORE + "vertex")])
        assert (verts.max(axis=0) - verts.min(axis=0)).tolist() == [10, 10, 10]
    xs = sorted(float(i.get("transform", "").split()[9]) for i in root.iter(CORE + "item"))
    assert xs == pytest.approx([10, 25, 40, 55])
