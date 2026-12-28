"""part_diff.py: compare a part with the version the user last saw."""

import json
from pathlib import Path

import pytest
from conftest import minimal_plan

import diff_models as dm
import part_diff as pd
import script_history as sh

BOX = "import cadquery as cq\nresult = cq.Workplane().box(20, 20, 20)\n"
CUBE = "result = result.union(cq.Workplane().box(10, 10, 10).translate((0, 0, 15)))\n"


@pytest.fixture
def lid(tmp_path):
    script = tmp_path / "build" / "lid.py"
    script.parent.mkdir()
    script.write_text(BOX, encoding="utf-8")
    return script


def _baseline(script):
    return script.parent / "diff_baseline" / f"{script.stem}.stl"


def _preview(script):
    folder = script.parent.parent / "preview"
    return sorted(p.name for p in folder.iterdir()) if folder.exists() else []


def test_first_version_only_stores_the_baseline(lid):
    r = pd.part_diff(lid)
    assert r == {"success": True, "errors": [], "mark": None, "diff": None}
    assert _baseline(lid).exists() and _preview(lid) == []
    assert [p.name for p in _baseline(lid).parent.iterdir()] == ["lid.stl"]  # no temp files


def test_changed_geometry_is_shown_and_becomes_the_baseline(lid):
    pd.part_diff(lid)
    lid.write_text(BOX + CUBE, encoding="utf-8")
    r = pd.part_diff(lid)
    assert r["success"] and not r["errors"]
    assert r["diff"]["only_b_volume"] == pytest.approx(1000)
    assert _preview(lid) == ["lid_diff.glb", "lid_diff.png"]
    assert Path(r["diff"]["png"]).is_file() and Path(r["diff"]["glb"]).is_file()
    assert pd.part_diff(lid)["diff"]["identical"]


def test_unchanged_geometry_shows_nothing(lid):
    pd.part_diff(lid)
    lid.write_text(BOX + CUBE, encoding="utf-8")
    png = Path(pd.part_diff(lid)["diff"]["png"])
    before = png.read_bytes()
    lid.write_text(BOX + "# refactored\n" + CUBE, encoding="utf-8")
    r = pd.part_diff(lid)
    assert r["diff"]["identical"] and r["diff"]["png"] is None and r["diff"]["glb"] is None
    assert png.read_bytes() == before


def test_accept_marks_and_plain_run_does_not(lid):
    pd.part_diff(lid)
    assert not (sh.history_dir(lid) / "log.jsonl").exists()
    r = pd.part_diff(lid, accept=True)
    assert r["mark"]["success"]
    lid.write_text(BOX + CUBE, encoding="utf-8")
    assert sh.restore(lid, "accepted")["success"]
    assert lid.read_text(encoding="utf-8") == BOX


def test_unions_are_compared_together_without_keep_out(lid):
    body = (
        "import cadquery as cq\n"
        "a = cq.Workplane().box(10, 10, 10)\n"
        "b = cq.Workplane().box(10, 10, {h}).translate((30, 0, 0))\n"
        "zone = cq.Workplane().box(5, 5, {z}).translate((60, 0, 0))\n"
        "result = {{'a': a, 'b': b, 'keep_out': {{'zone': zone}}}}\n"
    )
    lid.write_text(body.format(h=10, z=5), encoding="utf-8")
    assert pd.part_diff(lid)["errors"] == []
    lid.write_text(body.format(h=12, z=9), encoding="utf-8")
    diff = pd.part_diff(lid)["diff"]
    assert diff["volume_b"] == pytest.approx(2200)
    assert diff["only_b_volume"] == pytest.approx(200)


def test_failed_comparison_keeps_going(lid, monkeypatch, capsys):
    pd.part_diff(lid)
    old = _baseline(lid).read_bytes()
    lid.write_text(BOX + CUBE, encoding="utf-8")
    preview = lid.parent.parent / "preview"
    preview.mkdir()
    (preview / "lid_diff.glb").write_bytes(b"older change")

    def boom(*_args):
        raise RuntimeError("kernel says no")

    monkeypatch.setattr(dm, "_boolean", boom)
    assert pd.main([str(lid)]) == 0
    r = json.loads(capsys.readouterr().out)
    assert r["success"] and r["errors"][0]["type"] == "boolean_failed"
    assert Path(r["diff"]["png"]).is_file() and r["diff"]["glb"] is None
    assert _preview(lid) == ["lid_diff.png"]
    assert _baseline(lid).read_bytes() != old


def test_drawing_failure_still_replaces_the_baseline(lid, monkeypatch):
    pd.part_diff(lid)
    old = _baseline(lid).read_bytes()
    lid.write_text(BOX + CUBE, encoding="utf-8")

    def boom(*_args, **_kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(dm, "_render_png", boom)
    r = pd.part_diff(lid)
    assert r["success"] and r["errors"][0]["type"] == "diff_failed" and r["diff"] is None
    assert _baseline(lid).read_bytes() != old


def test_broken_script_accepted_as_is(lid):
    pd.part_diff(lid)
    old = _baseline(lid).read_bytes()
    lid.write_text("raise ValueError('no')\n", encoding="utf-8")
    r = pd.part_diff(lid, accept=True)
    assert r["success"] and r["mark"]["success"]
    assert r["errors"][0]["type"] == "script_error"
    assert _baseline(lid).read_bytes() == old


def test_missing_script_fails(tmp_path, capsys):
    assert pd.main([str(tmp_path / "none.py"), "--accept"]) == 1
    r = json.loads(capsys.readouterr().out)
    assert not r["success"] and r["errors"][0]["type"] == "no_script"


def test_script_output_does_not_break_the_json(lid, capsys):
    lid.write_text(BOX + "print('hello')\n", encoding="utf-8")
    assert pd.main([str(lid)]) == 0
    assert json.loads(capsys.readouterr().out)["success"]


def test_plan_only_change_is_seen(tmp_path, monkeypatch):
    monkeypatch.delenv("CQ_PLAN", raising=False)
    script = tmp_path / "build" / "plate.py"
    script.parent.mkdir()
    source = (
        "from blocks import Part\n\n"
        'part = Part("plate")\n'
        'plate = part.select("box", id="plate")\n'
        "part.resize(plate)\n"
        'part.place(plate, op="base")\n'
        "result = part.result()\n"
    )
    script.write_text(source, encoding="utf-8")

    def write_plan(h):
        part = {
            "id": "plate",
            "description": "Plate",
            "dimensions": {"w_mm": 40, "d_mm": 30, "h_mm": h},
            "blocks_needed": [{"name": "box", "id": "plate", "params": {"w": 40, "d": 30, "h": h}}],
        }
        plan = tmp_path / "BUILD_PLAN.json"
        plan.write_text(json.dumps(minimal_plan([part])), encoding="utf-8")

    write_plan(4)
    assert pd.part_diff(script)["errors"] == []
    write_plan(6)
    r = pd.part_diff(script)
    assert script.read_text(encoding="utf-8") == source
    assert not r["diff"]["identical"]
    assert r["diff"]["only_b_volume"] == pytest.approx(40 * 30 * 2)


def test_stage_sequence(lid):
    stub = lid.with_name("lid_stub.py")
    stub.write_text(BOX.replace("20, 20, 20", "20, 20, 2"), encoding="utf-8")
    assert pd.part_diff(stub)["diff"] is None
    # base shape: never compared with the stub
    assert pd.part_diff(lid)["diff"] is None
    features = (
        BOX
        + "result = result.cut(cq.Workplane().box(10, 10, 10).translate((0, 0, 5)))\n"
        + "result = result.union(cq.Workplane().box(4, 4, 6).translate((0, 0, -12)))\n"
    )
    lid.write_text(features, encoding="utf-8")
    diff = pd.part_diff(lid)["diff"]
    assert diff["only_a_volume"] == pytest.approx(1000)
    assert diff["only_b_volume"] == pytest.approx(80)
    accepted = pd.part_diff(lid, accept=True)
    assert accepted["mark"]["success"] and accepted["diff"]["identical"]
    assert accepted["diff"]["png"] is None
    assert _baseline(stub).exists() and _baseline(stub).read_bytes() != _baseline(lid).read_bytes()
