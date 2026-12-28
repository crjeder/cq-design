import json
import re

import cadquery as cq
import numpy as np
import pytest
import trimesh
from PIL import Image

import diff_models as dm
from diff_models import diff_models
from mesh_io import load_mesh


def _save(tmp_path, name, mesh):
    p = str(tmp_path / name)
    mesh.export(p)
    return p


def _box(size, at=(0, 0, 0)):
    return trimesh.creation.box(
        extents=size, transform=trimesh.transformations.translation_matrix(at)
    )


def test_added_cube(tmp_path):
    a = _save(tmp_path, "a.stl", _box((20, 20, 20)))
    # cube fully outside A, touching nothing shared
    b = _save(
        tmp_path,
        "b.stl",
        trimesh.util.concatenate([_box((20, 20, 20)), _box((10, 10, 10), (30, 0, 0))]),
    )
    png = str(tmp_path / "d.png")
    r = diff_models(a, b, png)
    assert r["success"] and not r["identical"]
    assert abs(r["only_b_volume"] - 1000) < 1e-3 and r["only_a_volume"] == 0
    assert (tmp_path / "d.png").exists() and r["png"] == png


def test_identical(tmp_path):
    a = _save(tmp_path, "a.stl", _box((5, 5, 5)))
    b = _save(tmp_path, "b.stl", _box((5, 5, 5)))
    r = diff_models(a, b)
    assert r["success"] and r["identical"] and r["only_a_volume"] == 0 == r["only_b_volume"]


def test_not_watertight(tmp_path):
    open_mesh = _box((5, 5, 5))
    open_mesh.faces = open_mesh.faces[:-2]
    a = _save(tmp_path, "a.stl", open_mesh)
    b = _save(tmp_path, "b.stl", _box((5, 5, 5)))
    png, glb = tmp_path / "d.png", tmp_path / "d.glb"
    r = diff_models(a, b, str(png), glb=str(glb))
    assert not r["success"] and r["errors"][0]["type"] == "not_watertight"
    # both versions are still drawn, uncoloured, and no 3D file is written
    assert r["png"] == str(png) and r["glb"] is None and not glb.exists()
    img = Image.open(png)
    assert img.width == 2 * dm._PANEL
    assert not _tinted(img, "red") and not _tinted(img, "green")


def test_boolean_failure_still_draws_both(tmp_path, monkeypatch):
    a = _save(tmp_path, "a.stl", _box((5, 5, 5)))

    def boom(*_args):
        raise RuntimeError("kernel says no")

    monkeypatch.setattr(dm, "_boolean", boom)
    r = diff_models(a, a, str(tmp_path / "d.png"))
    assert not r["success"] and r["errors"][0]["type"] == "boolean_failed"
    assert (tmp_path / "d.png").exists() and r["png"]


def test_unreadable_file_writes_nothing(tmp_path, monkeypatch, capsys):
    a = _save(tmp_path, "a.stl", _box((5, 5, 5)))
    png = tmp_path / "d.png"
    argv = ["diff_models.py", a, str(tmp_path / "none.stl"), "--png", str(png)]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit) as exc:
        dm.main()
    r = json.loads(capsys.readouterr().out)
    assert exc.value.code == 1 and r["errors"][0]["type"] == "load_failed"
    assert r["png"] is None and r["glb"] is None and not png.exists()


def _two_cubes(tmp_path, second_at):
    base = _box((40, 20, 20))
    parts = [base, _box((10, 10, 10), (0, 0, 15))]
    if second_at:
        parts.append(_box((6, 6, 6), second_at))
    return (
        _save(tmp_path, "a.stl", base),
        _save(tmp_path, "b.stl", trimesh.util.concatenate(parts)),
    )


REGION = (-10, -10, 10, 10, 10, 30)


def test_localized_inside_region(tmp_path):
    a, b = _two_cubes(tmp_path, None)
    r = diff_models(a, b, region=REGION, expect_volume=(900, 1100))
    assert r["localized"] and r["outside_volume"] < 1e-3
    assert r["volume_in_range"] and abs(r["volume_delta"] - 1000) < 1e-3
    assert r["changed_bbox"] == [[-5, -5, 10], [5, 5, 20]]


def test_collateral_outside_region(tmp_path):
    a, b = _two_cubes(tmp_path, (15, 0, 13))
    r = diff_models(a, b, region=REGION)
    assert not r["localized"] and abs(r["outside_volume"] - 216) < 1e-3


def test_volume_out_of_range(tmp_path):
    a, b = _two_cubes(tmp_path, None)
    assert diff_models(a, b, expect_volume=(2000, 3000))["volume_in_range"] is False


def test_checks_absent_are_null(tmp_path):
    a, b = _two_cubes(tmp_path, None)
    r = diff_models(a, b)
    assert r["localized"] is None and r["volume_in_range"] is None and r["region_fraction"] is None


def test_region_equal_to_bbox(tmp_path):
    a, b = _two_cubes(tmp_path, None)
    assert abs(diff_models(a, b, region=(-20, -10, -10, 20, 10, 10))["region_fraction"] - 1) < 1e-9


def _cad(tmp_path, name, wp, angular=0.1):
    p = str(tmp_path / name)
    cq.exporters.export(wp, p, tolerance=0.05, angularTolerance=angular)
    return p


def _classify(path_a, path_b):
    a, b = load_mesh(path_a), load_mesh(path_b)
    surface, classes = dm.classify_faces(dm._split(a, b, (path_a, path_b), {"errors": []}), a, b)
    return surface, classes


def _area(surface, classes, cls):
    return float(surface.area_faces[classes == cls].sum())


def _tinted(img, color, by=60, rows=None):
    """Pixels where one channel beats both others by more than `by` (panel rows only)."""
    arr = np.asarray(img).astype(int)[: 2 * (dm._TITLE_H + dm._PANEL)]
    if rows is not None:
        h = dm._TITLE_H + dm._PANEL
        arr = arr[rows * h : (rows + 1) * h]
    k = {"red": 0, "green": 1}[color]
    others = np.delete(arr, k, axis=2).max(axis=2)
    return int((arr[..., k] - others > by).sum())


BLOCK = (60, 40, 20)


def _pocket():
    """BLOCK with a 20 x 15 x 7 mm pocket in its bottom face."""
    return _box(BLOCK).difference(_box((20, 15, 8), (0, 0, -7)))


def test_pocket_faces_are_lowered(tmp_path):
    a, b = _save(tmp_path, "a.stl", _box(BLOCK)), _save(tmp_path, "b.stl", _pocket())
    surface, classes = _classify(a, b)
    assert _area(surface, classes, dm.LOWERED) == pytest.approx(20 * 15 + 2 * 7 * (20 + 15))
    assert not (classes == dm.RAISED).any()
    png = tmp_path / "d.png"
    r = diff_models(a, b, str(png))
    assert r["success"] and r["only_a_volume"] == pytest.approx(2100)
    img = Image.open(png)
    # full colour from below; from above it only shows through, paler
    assert _tinted(img, "red", rows=1) > 500
    assert _tinted(img, "red", by=20, rows=0) > 500 and not _tinted(img, "green")


def test_added_boss_faces_are_raised_and_close_up_is_larger(tmp_path):
    a = _save(tmp_path, "a.stl", _box(BLOCK))
    b = _save(tmp_path, "b.stl", _box(BLOCK).union(_box((3, 3, 2), (10, 5, 10.5))))
    surface, classes = _classify(a, b)
    assert _area(surface, classes, dm.RAISED) == pytest.approx(9 + 4 * 3 * 1.5)
    assert not (classes == dm.LOWERED).any()
    png = tmp_path / "d.png"
    diff_models(a, b, str(png))
    img = Image.open(png)
    assert img.width == 3 * dm._PANEL
    new = img.crop((dm._PANEL, 0, 2 * dm._PANEL, img.height))
    close = img.crop((2 * dm._PANEL, 0, 3 * dm._PANEL, img.height))
    assert _tinted(close, "green") > 10 * _tinted(new, "green") > 0
    assert not _tinted(img, "red")


def test_close_up_is_never_smaller_than_the_new_column(tmp_path):
    a = _save(tmp_path, "a.stl", _box(BLOCK))
    b = _save(tmp_path, "b.stl", _box((58, 38, 18)))  # every face moved
    png = tmp_path / "d.png"
    diff_models(a, b, str(png))
    img = Image.open(png)
    new, close = (img.crop((k * dm._PANEL, 0, (k + 1) * dm._PANEL, img.height)) for k in (1, 2))
    assert _tinted(close, "red") >= _tinted(new, "red") > 0


def test_removed_boss_colours_only_its_patch(tmp_path):
    a = _save(tmp_path, "a.stl", _box(BLOCK).union(_box((10, 10, 10), (12, 5, 14))))
    b = _save(tmp_path, "b.stl", _box(BLOCK))
    surface, classes = _classify(a, b)
    assert _area(surface, classes, dm.LOWERED) == pytest.approx(100)
    assert surface.area == pytest.approx(_box(BLOCK).area)


def test_closed_cavity_shows_through_in_both_directions(tmp_path):
    a = _save(tmp_path, "a.stl", _box(BLOCK))
    b = _save(tmp_path, "b.stl", _box(BLOCK).difference(_box((20, 10, 6))))
    png = tmp_path / "d.png"
    assert diff_models(a, b, str(png))["success"]
    img = Image.open(png)
    for row in (0, 1):
        assert _tinted(img, "red", by=20, rows=row) > 500


def test_identical_models_have_no_colour_and_no_close_up(tmp_path):
    a = _save(tmp_path, "a.stl", _box(BLOCK))
    png = tmp_path / "d.png"
    assert diff_models(a, a, str(png))["identical"]
    img = Image.open(png)
    assert img.width == 2 * dm._PANEL
    assert not _tinted(img, "red", by=10) and not _tinted(img, "green", by=10)


def test_disjoint_models_are_all_raised(tmp_path):
    a = _save(tmp_path, "a.stl", _box((5, 5, 5)))
    b = _save(tmp_path, "b.stl", _box((5, 5, 5), (20, 0, 0)))
    _, classes = _classify(a, b)
    assert (classes == dm.RAISED).all()


TUBE = cq.Workplane().circle(20).extrude(40).faces(">Z").workplane().hole(20)


def test_cross_hole_leaves_remeshed_tube_wall_gray(tmp_path):
    drill = cq.Workplane("XZ").center(0, 20).circle(4).extrude(30)
    surface, classes = _classify(
        _cad(tmp_path, "a.stl", TUBE), _cad(tmp_path, "b.stl", TUBE.cut(drill))
    )
    assert not (classes == dm.RAISED).any()
    lowered = surface.triangles[classes == dm.LOWERED].reshape(-1, 3)
    # only the wall of the r=4 hole at height 20
    assert len(lowered) and np.hypot(lowered[:, 0], lowered[:, 2] - 20).max() < 4.1


def test_retriangulated_tube_is_only_noise(tmp_path):
    a = _cad(tmp_path, "a.stl", TUBE)
    b = _cad(tmp_path, "b.stl", TUBE.rotate((0, 0, 0), (0, 0, 1), 1.7))
    surface, classes = _classify(a, b)
    assert not (classes != dm.UNCHANGED).any()
    r = diff_models(a, b)
    assert not r["identical"]
    text = " ".join(dm._caption(r, classes, False))
    assert "below 0.05 mm" in text and "Outer size" not in text


def test_glb_has_three_flat_colours_and_stands_upright(tmp_path):
    a = _save(tmp_path, "a.stl", _box(BLOCK))
    b = _save(tmp_path, "b.stl", _pocket().union(_box((10, 10, 8), (15, 8, 13))))
    glb = str(tmp_path / "d.glb")
    r = diff_models(a, b, glb=glb)
    assert r["success"] and r["glb"] == glb and r["png"] is None
    scene = trimesh.load_scene(glb)
    colours = {
        name: tuple(int(v) for v in g.visual.material.baseColorFactor)
        for name, g in scene.geometry.items()
    }
    assert colours == {
        "unchanged": (124, 124, 124, 255),
        "lowered": (178, 4, 4, 255),
        "raised": (4, 116, 12, 255),
    }
    assert scene.extents == pytest.approx([60, 27, 40])  # B is 27 mm tall in Z; glTF is Y-up
    up = scene.geometry["raised"].bounds[:, 1]
    assert up[1] == pytest.approx(17)  # the boss on top is up, not down


def _caption_of(tmp_path, mesh_a, mesh_b):
    a, b = _save(tmp_path, "a.stl", mesh_a), _save(tmp_path, "b.stl", mesh_b)
    _, classes = _classify(a, b)
    vanished = dm._vanished(dm._boolean("difference", load_mesh(a), load_mesh(b)), load_mesh(b))
    return " ".join(dm._caption(diff_models(a, b), classes, vanished))


def test_caption_of_a_removal(tmp_path):
    text = _caption_of(tmp_path, _box(BLOCK), _pocket())
    assert "Removed 2100.0 mm3, added 0.0 mm3." in text
    assert "Outer size" not in text and "Previous" not in text


def test_caption_names_size_change(tmp_path):
    text = _caption_of(tmp_path, _box((10, 10, 10)), _box((10, 10, 12)))
    assert "Outer size: Z +2.00 mm." in text


def test_caption_points_to_vanished_body(tmp_path):
    two = trimesh.util.concatenate([_box((20, 20, 20)), _box((5, 5, 5), (30, 0, 0))])
    text = _caption_of(tmp_path, two, _box((20, 20, 20)))
    assert "Removed 125.0 mm3" in text and "only in the Previous column" in text
    assert "below" not in text


def test_labels_use_compass_terms(tmp_path):
    text = _caption_of(tmp_path, _box(BLOCK), _pocket()) + " ".join(v[2] for v in dm._VIEWS)
    assert not re.search(r"\b(front|left|right)\b", text, re.IGNORECASE)
    assert "South-East" in text and "North-West" in text
