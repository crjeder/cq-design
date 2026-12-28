"""fit_gauge.py: cut a gauge around one interface, and suggest which ones are worth it."""

import json
import os
import subprocess
import sys

import cadquery as cq
import pytest
from conftest import REPO_ROOT, minimal_plan

import fit_gauge as fg
from freshness import script_hash
from mesh_io import load_mesh
from placement import apply_cq, transform_point
from write_assembly import assemble

SCRIPT = os.path.join(REPO_ROOT, "src", "fit_gauge.py")
# 120 x 80 x 30 plate: a 22 mm bearing seat (radius 11.12) over a radius 8 bore.
HOUSING = """import cadquery as cq
result = (cq.Workplane("XY").box(120, 80, 30, centered=(True, True, False))
          .faces(">Z").workplane().center(20, 10).circle(11.12).cutBlind(-7)
          .faces(">Z").workplane(origin=(20, 10, 30)).circle(8).cutThruAll())
"""
# Two walls on a floor; the box around the slot misses the floor at the default margin.
FORK = """import cadquery as cq
a = cq.Workplane("XY").box(60, 60, 5, centered=(True, True, False))
w = cq.Workplane("XY").pushPoints([(-6, 0), (6, 0)]).box(4, 60, 60, centered=(True, True, False))
result = a.union(w)
"""
SEAT = {
    "type": "bearing_seat",
    "name": "seat",
    "position_mm": [20, 10, 26.5],
    "diameter_mm": 22,
    "clearance_mm": 0.12,
}
SLOT = {"type": "slot", "position_mm": [0, 0, 45], "size_mm": [8, 10], "clearance_mm": 0.25}
FLAT: list = []
FLIPPED = [{"axis": "X", "angle_deg": 180}]
TILTED = [{"axis": "X", "angle_deg": 90}, {"axis": "Y", "angle_deg": 30}]


def project(
    tmp_path, script=HOUSING, ifaces=(SEAT,), rotate=FLAT, fmt="stl", unions=None, pid="housing"
):
    part = {"id": pid, "description": "p", "interfaces": [dict(i) for i in ifaces]}
    if unions:
        part["unions"] = [{"id": u} for u in unions]
    (tmp_path / "build").mkdir(exist_ok=True)
    (tmp_path / "build" / f"{pid}.py").write_text(script, encoding="utf-8")
    (tmp_path / "BUILD_PLAN.json").write_text(json.dumps(minimal_plan([part])), encoding="utf-8")
    (tmp_path / "profile.json").write_text(
        json.dumps({"slicer": {"preferred_format": fmt}}), encoding="utf-8"
    )
    digest = script_hash(str(tmp_path / "build" / f"{pid}.py"))
    accepted = {u: {"rotate": rotate, "source_script_hash": digest} for u in unions or [pid]}
    (tmp_path / "build" / "orientations.json").write_text(json.dumps(accepted), encoding="utf-8")
    return tmp_path


def errors(result):
    return [e["type"] for e in result["errors"]]


def nothing_written(root):
    return not (root / "out").exists()


def step_solids(path):
    shapes = cq.importers.importStep(path).solids().vals()
    return [s for s in shapes if isinstance(s, cq.Shape)]


def cylinder_radii(solid):
    return sorted(
        {
            round(f._geomAdaptor().Cylinder().Radius(), 4)
            for f in solid.Faces()
            if f.geomType() == "CYLINDER"
        }
    )


@pytest.mark.parametrize("rotate", [FLAT, FLIPPED, TILTED], ids=["flat", "flipped", "tilted"])
def test_gauge_is_a_piece_of_the_part(tmp_path, rotate):
    root = project(tmp_path, rotate=rotate, fmt="step")
    result = fg.cut("housing", "seat", root)
    assert result["success"], result["errors"]
    assert result["file"].endswith("out/gauge/housing_seat.step")
    solids = step_solids(result["file"])
    assert len(solids) == 1 and solids[0].isValid()
    assert cylinder_radii(solids[0]) == [8.0, 11.12]
    assert solids[0].BoundingBox().zmin == pytest.approx(0, abs=1e-6)
    assert result["volume_fraction"] < 0.1
    assert result["clearance_mm"] == 0.12


@pytest.mark.parametrize(("margin", "across"), [(5.0, 32), (10.0, 42)])
def test_margin_sets_the_size_and_stl_is_watertight(tmp_path, margin, across):
    result = fg.cut("housing", "seat", project(tmp_path), margin=margin)
    assert result["bbox_mm"]["x_mm"] == pytest.approx(across)
    assert result["bbox_mm"]["y_mm"] == pytest.approx(across)
    assert load_mesh(result["file"]).is_watertight


def test_unnamed_interface_is_selected_by_index_and_recut_replaces_the_file(tmp_path):
    unnamed = {k: v for k, v in SEAT.items() if k != "name"}
    root = project(tmp_path, ifaces=(SEAT, unnamed))
    first = fg.cut("housing", "1", root)
    assert first["file"].endswith("housing_1.stl")
    again = fg.cut("housing", "1", root, margin=10)
    assert again["file"] == first["file"] and again["bbox_mm"]["x_mm"] == pytest.approx(42)


@pytest.mark.parametrize(
    ("part", "iface", "kwargs", "error"),
    [
        ("nope", "seat", {}, "part_not_found"),
        ("housing", "bearing", {}, "interface_not_found"),
        ("housing", "seat", {"union": "other"}, "union_required"),
    ],
)
def test_selection_mistakes_are_named(tmp_path, part, iface, kwargs, error):
    root = project(tmp_path)
    result = fg.cut(part, iface, root, **kwargs)
    assert errors(result) == [error] and nothing_written(root)
    assert "seat" in result["errors"][0]["message"] or "housing" in result["errors"][0]["message"]


@pytest.mark.parametrize("field", ["position_mm", "diameter_mm"])
def test_interface_without_position_or_size(tmp_path, field):
    root = project(tmp_path, ifaces=({k: v for k, v in SEAT.items() if k != field},))
    result = fg.cut("housing", "seat", root)
    assert errors(result) == ["interface_not_measurable"] and nothing_written(root)
    assert field in result["errors"][0]["hint"]


def test_part_with_two_unions_needs_the_union(tmp_path):
    two = "import cadquery as cq\nb = cq.Workplane().box(20, 20, 20)\nresult = {'a': b, 'b': b}\n"
    seat = {**SEAT, "position_mm": [0, 0, 0], "diameter_mm": 4}
    root = project(tmp_path, script=two, ifaces=(seat,), unions=["a", "b"])
    result = fg.cut("housing", "seat", root)
    assert errors(result) == ["union_required"] and "a, b" in result["errors"][0]["message"]
    assert fg.cut("housing", "seat", root, union="b")["file"].endswith("b_seat.stl")


def test_orientation_missing_or_out_of_date(tmp_path):
    root = project(tmp_path)
    (root / "build" / "orientations.json").write_text("{}", encoding="utf-8")
    assert errors(fg.cut("housing", "seat", root)) == ["orientation_missing"]
    project(tmp_path)
    (root / "build" / "housing.py").write_text(HOUSING + "# edited\n", encoding="utf-8")
    result = fg.cut("housing", "seat", root)
    assert errors(result) == ["orientation_stale"] and "orientation" in result["errors"][0]["hint"]
    assert nothing_written(root)


def test_box_that_misses_the_part(tmp_path):
    root = project(tmp_path, ifaces=({**SEAT, "position_mm": [500, 0, 0]},))
    assert errors(fg.cut("housing", "seat", root)) == ["gauge_empty"] and nothing_written(root)


def test_slot_walls_fall_apart_until_the_margin_reaches_the_floor(tmp_path):
    root = project(tmp_path, script=FORK, ifaces=(SLOT,))
    result = fg.cut("housing", "0", root)
    assert errors(result) == ["gauge_disconnected"] and nothing_written(root)
    assert "--margin" in result["errors"][0]["hint"]
    joined = fg.cut("housing", "0", root, margin=35)
    assert joined["success"], joined["errors"]
    assert [w["type"] for w in joined["warnings"]] == ["gauge_not_small"]


def test_invalid_solid_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(cq.Shape, "isValid", lambda self: False)
    root = project(tmp_path)
    assert errors(fg.cut("housing", "seat", root)) == ["gauge_invalid"] and nothing_written(root)


def test_script_that_raises(tmp_path):
    root = project(tmp_path, script="raise RuntimeError('boom')\n")
    result = fg.cut("housing", "seat", root)
    assert errors(result) == ["script_error"] and "boom" in result["errors"][0]["message"]
    assert nothing_written(root)


def test_pose_dependent_geometry_matches_the_delivered_part(tmp_path):
    script = """import cadquery as cq
from blocks import print_up, teardrop_bore
cutter = teardrop_bore(10, 30, print_up=print_up()).translate((0, -15, 15))
result = cq.Workplane("XY").box(30, 30, 30, centered=(True, True, False)).cut(cutter)
"""
    hole = {**SEAT, "position_mm": [0, 0, 15], "diameter_mm": 10}
    rotate = [{"axis": "Y", "angle_deg": 90}]
    root = project(tmp_path, script=script, ifaces=(hole,), rotate=rotate, fmt="step")
    result = fg.cut("housing", "seat", root)
    assert result["success"], result["errors"]

    plan = json.loads((root / "BUILD_PLAN.json").read_text(encoding="utf-8"))
    asm = assemble(plan, str(root / "build"), {"housing": {"rotate": rotate}})
    part = apply_cq(asm["authored"]["housing"], {"rotate": rotate})
    box = (
        cq.Workplane("XY")
        .box(20, 20, 20)
        .translate(transform_point([0, 0, 15], {"rotate": rotate}))
    )
    expected = part.intersect(box).val().Volume()
    got = step_solids(result["file"])[0].Volume()
    assert got == pytest.approx(expected, rel=1e-6)
    # The teardrop peak follows the pose: a plain round bore would leave more material.
    pose_free = assemble(plan, str(root / "build"))["authored"]["housing"]
    assert asm["authored"]["housing"].val().Center() != pose_free.val().Center()


@pytest.mark.parametrize("fmt", ["3mf", "stl"])
def test_cli_prints_only_json_and_writes_the_profile_format(tmp_path, fmt):
    root = project(tmp_path, script="print('noise')\n" + HOUSING, fmt=fmt)
    run = subprocess.run(
        [sys.executable, SCRIPT, "cut", "housing", "seat", "--dir", str(root)],
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stderr
    data = json.loads(run.stdout)
    assert set(data) == {
        "success",
        "errors",
        "warnings",
        "file",
        "clearance_mm",
        "bbox_mm",
        "volume_fraction",
    }
    assert (root / "out" / "gauge" / f"housing_seat.{fmt}").is_file()
    assert "noise" in run.stderr
    bad = subprocess.run(
        [sys.executable, SCRIPT, "cut", "x", "seat", "--dir", str(root)],
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 1 and json.loads(bad.stdout)["errors"][0]["type"] == "part_not_found"


def report(root, uid, weight):
    recipe = None if weight is None else {"estimated_weight_g": weight}
    (root / "build" / f"{uid}.quality_gate.json").write_text(
        json.dumps({"print_recipe": recipe}), encoding="utf-8"
    )


@pytest.mark.parametrize(
    ("iface", "weight", "listed"),
    [
        (SEAT, 180, True),
        ({**SEAT, "clearance_mm": 0}, 50, True),
        (SEAT, 12, False),
        ({**SEAT, "type": "clearance_opening"}, 180, False),
        ({k: v for k, v in SEAT.items() if k != "clearance_mm"}, 180, False),
    ],
    ids=["heavy", "press-fit", "light", "opening", "no-fit"],
)
def test_suggest_picks_fits_on_heavy_parts(tmp_path, iface, weight, listed):
    root = project(tmp_path, ifaces=(iface,))
    report(root, "housing", weight)
    result = fg.suggest(root)
    assert result["success"] and not result["skipped"]
    assert [s["interface"] for s in result["suggestions"]] == (["seat"] if listed else [])
    if listed:
        assert result["suggestions"][0] == {
            "part": "housing",
            "interface": "seat",
            "type": "bearing_seat",
            "clearance_mm": iface["clearance_mm"],
            "part_weight_g": weight,
        }


@pytest.mark.parametrize("weight", ["no report", None], ids=["no-report", "null-recipe"])
def test_suggest_says_when_the_weight_is_unknown(tmp_path, weight):
    root = project(tmp_path)
    if weight is None:
        report(root, "housing", None)
    result = fg.suggest(root)
    assert result["success"] and not result["suggestions"]
    assert result["skipped"] == [
        {"part": "housing", "reason": "no part weight in a quality-gate report"}
    ]


def test_suggest_names_the_missing_position(tmp_path):
    root = project(tmp_path, ifaces=({k: v for k, v in SEAT.items() if k != "position_mm"},))
    report(root, "housing", 180)
    (skip,) = fg.suggest(root)["skipped"]
    assert skip["interface"] == "seat" and "position_mm" in skip["reason"]


def test_suggest_lists_unions_and_ignores_cad_and_copies(tmp_path):
    root = project(tmp_path, unions=["a", "b"])
    report(root, "b", 90)
    assert fg.suggest(root)["suggestions"][0]["unions"] == ["a", "b"]
    path = root / "BUILD_PLAN.json"
    plan = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**plan, "design_intent": "cad"}), encoding="utf-8")
    assert fg.suggest(root)["suggestions"] == []
    plan["parts"][0]["copy_of"] = {"part": "other"}
    path.write_text(json.dumps(plan), encoding="utf-8")
    assert fg.suggest(root)["suggestions"] == []


def test_suggest_runs_without_cadquery(tmp_path):
    root = project(tmp_path)
    report(root, "housing", 180)
    code = (
        "import sys, fit_gauge as fg; r = fg.suggest(sys.argv[1]); "
        "assert r['suggestions'] and 'cadquery' not in sys.modules"
    )
    env = {**os.environ, "PYTHONPATH": os.path.join(REPO_ROOT, "src")}
    subprocess.run([sys.executable, "-c", code, str(root)], env=env, check=True)


def test_suggest_without_a_plan_fails(tmp_path):
    assert errors(fg.suggest(tmp_path)) == ["file_error"]
