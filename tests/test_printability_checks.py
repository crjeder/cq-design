"""mesh_io print-pose checks (#403): build volume, floating, hole ceiling, pin, text."""

import json

import numpy as np
import pytest
import trimesh

import mesh_io
import quality_gate


def _box(size, at):
    m = trimesh.creation.box(extents=size)
    m.apply_translation(at)
    return m


def _cyl(radius, height, at, invert=False):
    m = trimesh.creation.cylinder(radius=radius, height=height, sections=32)
    m.apply_translation(at)
    if invert:
        m.invert()
    return m


def _cat(*parts):
    return trimesh.util.concatenate(parts)


# --- build volume -------------------------------------------------------------------


def test_build_volume_too_tall():
    r = mesh_io.build_volume_metrics(
        _box([10, 10, 300], [0, 0, 150]), {"x": 200, "y": 200, "z": 250}
    )
    assert (r["fits"], r["axis"], r["extent_mm"][2]) == (False, "z", 300.0)
    assert r["location_xyz_mm"][2] == 300.0


def test_build_volume_fits_only_yawed():
    bar = _box([250, 20, 5], [0, 0, 2.5])
    assert mesh_io.build_volume_metrics(bar, {"x": 200, "y": 200, "z": 250})["fits"]
    assert mesh_io.build_volume_metrics(bar, {"x": 200, "y": 100, "z": 250})["axis"] == "xy"


def test_build_volume_fits():
    assert mesh_io.build_volume_metrics(
        _box([50, 50, 50], [0, 0, 25]), {"x": 100, "y": 100, "z": 100}
    )["fits"]


# --- floating ----------------------------------------------------------------------


def _base():
    return _box([40, 40, 5], [0, 0, 2.5])


def test_floating_hovering_block():
    r = mesh_io.floating_regions(_cat(_base(), _box([10, 10, 5], [0, 0, 15])), 0.2)
    assert r["count"] == 1
    assert abs(r["locations_xyz_mm"][0][2] - 12.5) < 1e-6


def test_floating_ignores_bed_resting_and_supported_blocks():
    assert mesh_io.floating_regions(_base(), 0.2)["count"] == 0
    resting = _cat(_base(), _box([10, 10, 5], [0, 0, 7.5]))  # underside on base top (z=5)
    assert mesh_io.floating_regions(resting, 0.2)["count"] == 0


def test_floating_ignores_shelf_off_a_wall():
    # One watertight L-profile (wall + shelf at z 20..23), extruded along Y.
    v = np.array([[0, 0], [5, 0], [5, 20], [25, 20], [25, 23], [5, 23], [0, 23]], float)
    f = [[0, 1, 2], [0, 2, 5], [0, 5, 6], [2, 3, 4], [2, 4, 5]]
    m = trimesh.creation.extrude_triangulation(v, f, 40)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    assert mesh_io.floating_regions(m, 0.2)["count"] == 0


# --- hole ceiling -----------------------------------------------------------------


def test_hole_ceiling_round_void():
    part = _cat(_box([30, 30, 20], [0, 0, 10]), _cyl(3, 4, [0, 0, 6], invert=True))
    r = mesh_io.hole_ceilings(part)
    assert len(r) == 1
    assert abs(r[0]["diameter_mm"] - 6) < 0.1
    assert abs(r[0]["location_xyz_mm"][2] - 8) < 1e-6


def test_hole_ceiling_ignores_plain_block():
    assert mesh_io.hole_ceilings(_box([30, 30, 20], [0, 0, 10])) == []


# --- thin pin ---------------------------------------------------------------------


def test_thin_pin_flags_slender_post_only():
    plate = _box([20, 20, 2], [0, 0, 1])
    thin = _cat(plate, _cyl(0.3, 8, [0, 0, 6]))
    r = mesh_io.thin_pins(thin, 0.45)
    assert r["count"] == 1 and abs(r["min_width_mm"] - 0.6) < 0.01
    assert mesh_io.thin_pins(_cat(plate, _cyl(1.5, 8, [0, 0, 6])), 0.45)["count"] == 0


def test_thin_pin_ignores_rib_and_bore():
    plate = _box([20, 20, 2], [0, 0, 1])
    assert mesh_io.thin_pins(_cat(plate, _box([0.6, 10, 8], [0, 0, 6])), 0.45)["count"] == 0
    assert (
        mesh_io.thin_pins(_cat(plate, _cyl(0.3, 1.5, [0, 0, 1], invert=True)), 0.45)["count"] == 0
    )


# --- small text -------------------------------------------------------------------


def _strokes(width, raised=True):
    plate = _box([40, 20, 3], [0, 0, 1.5])
    bars = [_box([width, 8, 0.4], [-6 + 3 * i, 0, 3.2 if raised else 1.5]) for i in range(4)]
    if not raised:
        for b in bars:
            b.invert()
    return _cat(plate, *bars)


def test_small_text_raised_and_engraved():
    for raised in (True, False):
        r = mesh_io.thin_strokes(_strokes(0.25, raised), 0.4)
        assert r["cluster_count"] == 1 and abs(r["min_stroke_mm"] - 0.25) < 0.02, raised


def test_small_text_ignores_legible_and_sparse():
    assert mesh_io.thin_strokes(_strokes(0.8), 0.4)["cluster_count"] == 0
    two = _cat(
        _box([40, 20, 3], [0, 0, 1.5]),
        _box([0.25, 8, 0.4], [0, 0, 3.2]),
        _box([0.25, 8, 0.4], [3, 0, 3.2]),
    )
    assert mesh_io.thin_strokes(two, 0.4)["cluster_count"] == 0


# --- gate integration -------------------------------------------------------------

LIMITS = {
    "build_volume_mm": {"x": 200, "y": 200, "z": 250},
    "nozzle_mm": 0.4,
    "profile_nozzle_mm": 0.4,
    "line_width_mm": 0.45,
}

CASES = {
    "build_volume_exceeded": (_box([10, 10, 300], [0, 0, 150]), "error"),
    "floating_region": (_cat(_base(), _box([10, 10, 5], [0, 0, 15])), "warning"),
    "hole_ceiling": (
        _cat(_box([30, 30, 20], [0, 0, 10]), _cyl(7, 4, [0, 0, 6], invert=True)),
        "warning",
    ),
    "thin_pin": (_cat(_box([20, 20, 2], [0, 0, 1]), _cyl(0.3, 8, [0, 0, 6])), "warning"),
    "small_text": (_strokes(0.25), "warning"),
}


def _stl(tmp_path, mesh):
    path = tmp_path / "part.stl"
    mesh.export(path)
    return str(path)


@pytest.mark.parametrize("type_", CASES)
def test_gate_emits_typed_finding_with_location(tmp_path, type_):
    mesh, severity = CASES[type_]
    issues = quality_gate._analyze_stl(_stl(tmp_path, mesh), 45.0, limits=LIMITS)
    hit = [i for i in issues if i["type"] == type_]
    assert len(hit) == 1 and hit[0]["severity"] == severity
    assert hit[0].get("location_xyz_mm") or hit[0].get("locations_xyz_mm")


def test_gate_skips_checks_without_profile_values(tmp_path):
    issues = quality_gate._analyze_stl(_stl(tmp_path, CASES["build_volume_exceeded"][0]), 45.0)
    assert not [i for i in issues if i["type"] == "build_volume_exceeded"]
    issues = quality_gate._analyze_stl(_stl(tmp_path, CASES["thin_pin"][0]), 45.0, limits={})
    assert not [i for i in issues if i["type"] == "thin_pin"]


def test_hole_ceiling_is_info_for_narrow_bore(tmp_path):
    part = _cat(_box([30, 30, 20], [0, 0, 10]), _cyl(3, 4, [0, 0, 6], invert=True))
    issues = quality_gate._analyze_stl(_stl(tmp_path, part), 45.0, limits=LIMITS)
    assert [i["severity"] for i in issues if i["type"] == "hole_ceiling"] == ["info"]


@pytest.mark.parametrize("cad", [False, True])
def test_run_gate_reads_profile_and_drops_for_cad(monkeypatch, tmp_path, cad):
    plan: dict = {"constraints": {"overhang_max_deg": 45}}
    if cad:
        plan["design_intent"] = "cad"
    (tmp_path / "BUILD_PLAN.json").write_text(json.dumps(plan))
    (tmp_path / "profile.json").write_text(
        json.dumps({"build_volume_mm": LIMITS["build_volume_mm"]})
    )
    script = tmp_path / "part.py"
    script.write_text("result = None\n")
    stl = _stl(tmp_path, CASES["build_volume_exceeded"][0])
    monkeypatch.setattr(quality_gate, "_run_wrapper_check", lambda *a, **k: ([], stl, {}, [stl]))
    monkeypatch.setattr(quality_gate, "_run_plan_validation_stage", lambda *a, **k: [])
    report = quality_gate.run_gate(str(script), str(tmp_path / "BUILD_PLAN.json"))
    found = [i for i in report["issues"] if i["type"] == "build_volume_exceeded"]
    assert bool(found) != cad
    if found:
        assert report["passed"] is False and found[0]["action"] == "fix"
