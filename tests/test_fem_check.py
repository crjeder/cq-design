"""Tests for src/fem_check.py.

Skip-path tests (missing load case fields, unknown material, an anchor naming a
missing/incomplete interface, and a simulated missing dependency) run without the
optional `fem` group. Solve-path tests need real geometry solved by gmsh/scikit-fem and
are individually marked `@_needs_fem` (not a module-level `importorskip`, which would
skip collection of the whole module -- including the skip-path tests above that need no
gmsh/skfem at all) so they alone skip when the `fem` group is not installed
(`uv sync --group fem`).
"""

import importlib.util
import json
import os
import subprocess
import sys

import cadquery as cq
import numpy as np
import pytest

import fem_check
from fem_check import _resolve_boundary_conditions, failure_index, run_fem_check

FEM_CHECK = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "fem_check.py"
)


def _plan(load=None, material="PETG", interfaces=None):
    return {
        "material": material,
        "parts": [
            {
                "id": "bracket",
                "interfaces": interfaces or [],
                **({"load": load} if load is not None else {}),
            }
        ],
    }


# ---- precondition / skip-path tests (no gmsh/skfem needed) ----


def test_missing_load_is_skipped():
    result = run_fem_check("unused.step", _plan(load=None), "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "load" in result["reason"]


def test_missing_magnitude_is_skipped():
    plan = _plan(load={"dir": [0, 0, -1], "applied_at": "a", "grounded_at": ["b"]})
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "magnitude_n" in result["reason"]


def test_missing_applied_at_is_skipped():
    plan = _plan(load={"dir": [0, 0, -1], "magnitude_n": 1.0, "grounded_at": ["b"]})
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "applied_at" in result["reason"]


def test_missing_grounded_at_is_skipped():
    plan = _plan(load={"dir": [0, 0, -1], "magnitude_n": 1.0, "applied_at": "a"})
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "grounded_at" in result["reason"]


def test_applied_at_naming_missing_interface_is_skipped():
    plan = _plan(
        load={
            "dir": [0, 0, -1],
            "magnitude_n": 1.0,
            "applied_at": "nope",
            "grounded_at": ["also_nope"],
        }
    )
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "nope" in result["reason"]


def test_anchor_without_position_mm_is_skipped():
    plan = _plan(
        load={
            "dir": [0, 0, -1],
            "magnitude_n": 1.0,
            "applied_at": "tip",
            "grounded_at": ["root"],
        },
        interfaces=[
            {"type": "shelf", "name": "tip", "diameter_mm": 5, "axis": [1, 0, 0]},  # no position_mm
            {
                "type": "screw_boss",
                "name": "root",
                "position_mm": [0, 0, 0],
                "diameter_mm": 5,
                "axis": [1, 0, 0],
            },
        ],
    )
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "position_mm" in result["reason"]


def test_anchor_without_diameter_or_size_is_skipped():
    plan = _plan(
        load={
            "dir": [0, 0, -1],
            "magnitude_n": 1.0,
            "applied_at": "tip",
            "grounded_at": ["root"],
        },
        interfaces=[
            {"type": "shelf", "name": "tip", "position_mm": [10, 0, 0]},  # no size
            {
                "type": "screw_boss",
                "name": "root",
                "position_mm": [0, 0, 0],
                "diameter_mm": 5,
                "axis": [1, 0, 0],
            },
        ],
    )
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "footprint" in result["reason"] or "diameter_mm" in result["reason"]


def test_unknown_material_is_skipped():
    plan = _plan(
        load={
            "dir": [0, 0, -1],
            "magnitude_n": 1.0,
            "applied_at": "tip",
            "grounded_at": ["root"],
        },
        material="Unobtainium",
        interfaces=[
            {
                "type": "shelf",
                "name": "tip",
                "position_mm": [10, 0, 0],
                "diameter_mm": 5,
                "axis": [1, 0, 0],
            },
            {
                "type": "screw_boss",
                "name": "root",
                "position_mm": [0, 0, 0],
                "diameter_mm": 5,
                "axis": [1, 0, 0],
            },
        ],
    )
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "Unobtainium" in result["reason"]


def test_part_not_found_is_skipped():
    plan = _plan(load=None)
    result = run_fem_check("unused.step", plan, "does_not_exist", 1.0)
    assert result["status"] == "skipped"


def test_missing_dependencies_is_skipped(monkeypatch):
    monkeypatch.setattr(
        fem_check,
        "_probe_dependencies",
        lambda: (None, None, "gmsh not installed (optional 'fem' dependency group)"),
    )
    plan = _plan(
        load={
            "dir": [0, 0, -1],
            "magnitude_n": 1.0,
            "applied_at": "tip",
            "grounded_at": ["root"],
        },
        interfaces=[
            {
                "type": "shelf",
                "name": "tip",
                "position_mm": [10, 0, 0],
                "diameter_mm": 5,
                "axis": [1, 0, 0],
            },
            {
                "type": "screw_boss",
                "name": "root",
                "position_mm": [0, 0, 0],
                "diameter_mm": 5,
                "axis": [1, 0, 0],
            },
        ],
    )
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "gmsh" in result["reason"]
    assert "fem" in result["reason"]


def test_result_always_exits_0_on_skip(tmp_path):
    plan_path = tmp_path / "BUILD_PLAN.json"
    plan_path.write_text(json.dumps(_plan(load=None)))
    result = subprocess.run(
        [
            sys.executable,
            FEM_CHECK,
            "unused.step",
            "--plan",
            str(plan_path),
            "--part",
            "bracket",
            "--mesh-size",
            "1.0",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert data["status"] == "skipped"


def test_mesh_size_is_required_argument(tmp_path):
    plan_path = tmp_path / "BUILD_PLAN.json"
    plan_path.write_text(json.dumps(_plan(load=None)))
    result = subprocess.run(
        [sys.executable, FEM_CHECK, "unused.step", "--plan", str(plan_path), "--part", "bracket"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "mesh-size" in result.stderr


# ---- pure-function unit tests (no gmsh/skfem needed) ----


def test_failure_index_dominant_term_selected():
    # sigma_zz dominant relative to S_z
    sigma = np.diag([1.0, 1.0, 20.0])
    fi = failure_index(sigma, s_z=25.0, s_shear=20.0, s_inplane=45.0)
    assert fi == pytest.approx(20.0 / 25.0)


def test_resolve_boundary_conditions_applied_dir_overrides():
    part = {
        "load": {
            "dir": [0, 0, -1],
            "applied_dir": [0, -0.5, -1],
            "magnitude_n": 1.0,
            "applied_at": "tip",
            "grounded_at": ["root"],
        },
        "interfaces": [
            {"name": "tip", "position_mm": [10, 0, 0], "diameter_mm": 5, "axis": [1, 0, 0]},
            {"name": "root", "position_mm": [0, 0, 0], "diameter_mm": 5, "axis": [1, 0, 0]},
        ],
    }
    bc, reason = _resolve_boundary_conditions(part)
    assert reason is None
    assert bc is not None
    assert list(bc["dir"]) == [0, -0.5, -1]


def test_thickness_mismatch_warning_absent_when_close(tmp_path):
    from fem_check import _resolve_shell_thicknesses, _thickness_mismatch_warning

    plan = {"nozzle_mm": 0.4, "constraints": {"wall_min_mm": 1.2, "top_bottom_layers": 6}}
    wall_mm, topbot_mm = _resolve_shell_thicknesses(plan)  # 6 * (0.4 * 0.5) = 1.2, 0% diff
    assert _thickness_mismatch_warning(wall_mm, topbot_mm) is None


def test_thickness_mismatch_warning_present_when_divergent(tmp_path):
    from fem_check import _resolve_shell_thicknesses, _thickness_mismatch_warning

    # wall 1.2mm vs top/bottom 4 * (0.4 * 0.5) = 0.8mm -> 33% diff
    plan = {"nozzle_mm": 0.4, "constraints": {"wall_min_mm": 1.2}}
    wall_mm, topbot_mm = _resolve_shell_thicknesses(plan)
    warning = _thickness_mismatch_warning(wall_mm, topbot_mm)
    assert warning is not None
    assert warning["wall_min_mm"] == pytest.approx(1.2)
    assert warning["top_bottom_mm"] == pytest.approx(0.8)
    assert warning["pct_diff"] == pytest.approx(0.4 / 1.2, abs=1e-3)


def test_resolve_shell_thicknesses_reads_profile_motion_layer_height(tmp_path):
    from fem_check import _resolve_shell_thicknesses

    plan_path = tmp_path / "BUILD_PLAN.json"
    plan_path.write_text("{}", encoding="utf-8")
    (tmp_path / "profile.json").write_text(
        json.dumps({"motion": {"layer_height_mm": 0.3}}), encoding="utf-8"
    )
    plan = {"nozzle_mm": 0.4, "constraints": {"wall_min_mm": 1.2, "top_bottom_layers": 4}}

    _, topbot_mm = _resolve_shell_thicknesses(plan, plan_path=str(plan_path))
    assert topbot_mm == pytest.approx(1.2)  # 4 * 0.3, not 4 * (0.4 * 0.5)


def test_resolve_boundary_conditions_falls_back_to_dir():
    part = {
        "load": {
            "dir": [1, 0, 0],
            "magnitude_n": 1.0,
            "applied_at": "tip",
            "grounded_at": ["root"],
        },
        "interfaces": [
            {"name": "tip", "position_mm": [10, 0, 0], "diameter_mm": 5, "axis": [1, 0, 0]},
            {"name": "root", "position_mm": [0, 0, 0], "diameter_mm": 5, "axis": [1, 0, 0]},
        ],
    }
    bc, reason = _resolve_boundary_conditions(part)
    assert reason is None
    assert bc is not None
    assert list(bc["dir"]) == [1, 0, 0]


def test_anchor_without_axis_is_skipped():
    plan = _plan(
        load={"dir": [0, 0, -1], "magnitude_n": 1.0, "applied_at": "tip", "grounded_at": ["root"]},
        interfaces=[
            {"type": "shelf", "name": "tip", "position_mm": [10, 0, 0], "size_mm": [5, 5]},
            {
                "type": "screw_boss",
                "name": "root",
                "position_mm": [0, 0, 0],
                "diameter_mm": 5,
                "axis": [0, 0, 1],
            },
        ],
    )
    result = run_fem_check("unused.step", plan, "bracket", 1.0)
    assert result["status"] == "skipped"
    assert "tip" in result["reason"] and "axis" in result["reason"]


def test_node_weights_follow_area():
    from fem_check import _node_weights

    tris = np.array([[0, 1, 2], [2, 3, 4]])
    weights = _node_weights(tris, np.array([3.0, 1.0]), 6)
    assert weights.sum() == pytest.approx(1.0)
    assert weights[0] == pytest.approx(0.25)  # big triangle only: 3/3 of 4 total
    assert weights[4] == pytest.approx(1.0 / 12)  # small triangle only
    assert weights[2] == pytest.approx(1.0 / 3)  # shared node gets both shares
    assert weights[5] == 0.0


# ---- solve-path tests: need gmsh + scikit-fem ----
#
# A module-level `pytest.importorskip` would skip collection of the WHOLE module,
# including the precondition/skip-path tests above that need no gmsh/skfem at all --
# so each solve-path test is individually marked instead, via this decorator.

_needs_fem = pytest.mark.skipif(
    importlib.util.find_spec("gmsh") is None or importlib.util.find_spec("skfem") is None,
    reason="fem dependency group not installed (uv sync --group fem)",
)


@pytest.fixture(scope="module")
def box_step(tmp_path_factory):
    """20x10x10 mm box centered at origin, build-pose X=long axis. Sized so a 4mm
    shell wall (see `_cantilever_plan`'s `wall_min_mm`) leaves a real void in every
    dimension -- the FEM advisor now solves only the wall-thickness shell, not the full
    solid, so the box must be thick enough relative to the wall for that shell to mesh
    without collapsing to near-zero thickness."""
    path = tmp_path_factory.mktemp("fem") / "box.step"
    box = cq.Workplane("XY").box(20, 10, 10)
    cq.exporters.export(box, str(path))
    return str(path)


def _cantilever_plan(load_dir, magnitude_n=5.0):
    return {
        "material": "PETG",
        "constraints": {"wall_min_mm": 4.0},
        "parts": [
            {
                "id": "bar",
                "interfaces": [
                    {
                        "type": "screw_boss",
                        "name": "fixed_end",
                        "position_mm": [-10, 0, 0],
                        "size_mm": [10, 10],
                        "axis": [-1, 0, 0],
                    },
                    {
                        "type": "shelf",
                        "name": "pull_end",
                        "position_mm": [10, 0, 0],
                        "size_mm": [10, 10],
                        "axis": [1, 0, 0],
                    },
                ],
                "load": {
                    "dir": load_dir,
                    "magnitude_n": magnitude_n,
                    "applied_at": "pull_end",
                    "grounded_at": ["fixed_end"],
                },
            }
        ],
    }


@_needs_fem
def test_solve_path_gives_ok_status_and_sane_fields(box_step):
    result = run_fem_check(box_step, _cantilever_plan([0, 0, -1]), "bar", mesh_size=1.5)
    assert result["status"] == "ok"
    assert result["mesh"]["node_count"] > 0
    assert result["mesh"]["element_count"] > 0
    assert result["authored_frame"]["fi_max"] >= result["authored_frame"]["fi_p99"] >= 0
    assert len(result["candidates"]) >= 6  # at least the six axis-aligned candidates
    for c in result["candidates"]:
        assert c["fi_max"] >= c["fi_p99"] >= 0


@_needs_fem
def test_boundary_conditions_are_echoed(box_step):
    result = run_fem_check(box_step, _cantilever_plan([0, 0, -1]), "bar", mesh_size=1.5)
    bc = result["boundary_conditions"]
    assert bc["applied"]["name"] == "pull_end"
    assert bc["applied"]["node_count"] > 0
    assert bc["grounded"][0]["name"] == "fixed_end"
    assert bc["grounded"][0]["node_count"] > 0


@_needs_fem
def test_load_across_layers_scores_worse_than_in_plane(box_step):
    """Axial tension along X: candidates that keep X (the load/stress axis) in the
    layer plane must score a lower (better) failure index than the candidate that
    puts X along build Z (load/stress across layers)."""
    plan = _cantilever_plan([1, 0, 0], magnitude_n=20.0)
    result = run_fem_check(box_step, plan, "bar", mesh_size=1.5)
    by_normal = {tuple(c["normal"]): c["fi_p99"] for c in result["candidates"]}
    across_layers = by_normal[(1.0, 0.0, 0.0)]  # X -> build Z: load across layers
    in_plane = by_normal[(0.0, 1.0, 0.0)]  # Y -> build Z: load (X) stays in-plane
    assert across_layers > in_plane


@_needs_fem
def test_applied_dir_changes_solved_field(box_step):
    plan_a = _cantilever_plan([0, 0, -1])
    plan_b = _cantilever_plan([0, 0, -1])
    plan_b["parts"][0]["load"]["applied_dir"] = [0, -1, -1]

    result_a = run_fem_check(box_step, plan_a, "bar", mesh_size=1.5)
    result_b = run_fem_check(box_step, plan_b, "bar", mesh_size=1.5)
    dir_a = result_a["boundary_conditions"]["applied_dir"]
    dir_b = result_b["boundary_conditions"]["applied_dir"]
    assert dir_a != dir_b
    assert result_a["authored_frame"]["fi_max"] != result_b["authored_frame"]["fi_max"]


@_needs_fem
def test_mesh_independence_of_fi_p99(box_step):
    coarse = run_fem_check(box_step, _cantilever_plan([0, 0, -1]), "bar", mesh_size=2.0)
    fine = run_fem_check(box_step, _cantilever_plan([0, 0, -1]), "bar", mesh_size=1.0)
    assert coarse["status"] == "ok" and fine["status"] == "ok"
    assert coarse["mesh"]["mesh_size_mm"] == 2.0
    assert fine["mesh"]["mesh_size_mm"] == 1.0
    assert coarse["mesh"]["element_count"] != fine["mesh"]["element_count"]
    # fi_p99 (used downstream) should stay within the same order of magnitude across
    # a 2x mesh refinement even though fi_max (sensitive to local BC-patch artifacts)
    # may move more.
    ratio = fine["authored_frame"]["fi_p99"] / coarse["authored_frame"]["fi_p99"]
    assert 0.3 < ratio < 3.0


@_needs_fem
def test_concentration_ratio_and_hint_present(box_step):
    result = run_fem_check(box_step, _cantilever_plan([0, 0, -1]), "bar", mesh_size=1.5)
    assert result["concentration_ratio"] >= 1.0
    assert result["hint"]
    if result["concentration_ratio"] > result["concentration_threshold"]:
        assert "fillet" in result["hint"] or "chamfer" in result["hint"]
    else:
        assert "thicken" in result["hint"] or "orient" in result["hint"]


@pytest.fixture(scope="module")
def plate_step(tmp_path_factory):
    """30x20x6 mm plate centred at origin with a 5 mm through bore along Z at x=-10."""
    path = tmp_path_factory.mktemp("fem") / "plate.step"
    plate = cq.Workplane("XY").box(30, 20, 6).faces(">Z").workplane().center(-10, 0).hole(5)
    cq.exporters.export(plate, str(path))
    return str(path)


def _plate_plan(bore_pos=(-10, 0, 0), pad_pos=(15, 0, 0), pad_axis=(1, 0, 0)):
    return {
        "material": "PETG",
        "constraints": {"wall_min_mm": 1.2},
        "parts": [
            {
                "id": "plate",
                "interfaces": [
                    {
                        "type": "screw_mount",
                        "name": "screw",
                        "position_mm": list(bore_pos),
                        "diameter_mm": 5,
                        "axis": [0, 0, 1],
                    },
                    {
                        "type": "shelf",
                        "name": "pad",
                        "position_mm": list(pad_pos),
                        "size_mm": [20, 6],
                        "axis": list(pad_axis),
                    },
                ],
                "load": {
                    "dir": [0, 0, -1],
                    "magnitude_n": 5.0,
                    "applied_at": "pad",
                    "grounded_at": ["screw"],
                },
            }
        ],
    }


def _plate_surface(plate_step, mesh_size=1.0, wall=1.2):
    from fem_check import _probe_dependencies, _surface, mesh_step

    gmsh_mod, _, _ = _probe_dependencies()
    m = mesh_step(gmsh_mod, plate_step, mesh_size, wall)
    return m["points"], _surface(m["points"], m["tets"], m["boundary_tris"])


@_needs_fem
def test_fastener_patch_is_only_the_bore_wall(plate_step):
    from fem_check import _fastener_patch

    points, surf = _plate_surface(plate_step)
    center, axis = np.array([-10.0, 0, 0]), np.array([0.0, 0, 1])
    mask = _fastener_patch(surf, points, center, axis, 2.5, 0.5)
    nodes = points[np.unique(surf["tris"][mask])]
    radial = np.linalg.norm((nodes - center)[:, :2], axis=1)
    assert mask.any()
    assert np.allclose(radial, 2.5, atol=0.05)
    assert nodes[:, 2].min() == pytest.approx(-3.0) and nodes[:, 2].max() == pytest.approx(3.0)


@_needs_fem
def test_plate_solve_reports_patches(plate_step):
    result = run_fem_check(plate_step, _plate_plan(), "plate", mesh_size=1.0)
    assert result["status"] == "ok", result.get("reason")
    bc = result["boundary_conditions"]
    screw = bc["grounded"][0]
    assert screw["kind"] == "fastener"
    assert screw["centroid_mm"][0] == pytest.approx(-10.0, abs=0.1)
    assert screw["centroid_mm"][1] == pytest.approx(0.0, abs=0.1)
    assert screw["area_mm2"] == pytest.approx(np.pi * 5 * 6, rel=0.05)
    pad = bc["applied"]
    assert pad["kind"] == "contact"
    assert pad["coverage"] == pytest.approx(1.0, abs=0.02)
    assert pad["centroid_mm"][0] == pytest.approx(15.0)


@_needs_fem
def test_contact_patch_from_pad_centre_picks_outer_face(box_step):
    """position_mm inside the part (pad bbox centre) still lands on the x=+10 face, not
    the cavity-side face that also lies in the rectangle."""
    plan = _cantilever_plan([0, 0, -1])
    plan["parts"][0]["interfaces"][1]["position_mm"] = [5, 0, 0]
    result = run_fem_check(box_step, plan, "bar", mesh_size=1.5)
    applied = result["boundary_conditions"]["applied"]
    assert applied["centroid_mm"][0] == pytest.approx(10.0)
    assert applied["area_mm2"] == pytest.approx(100.0, rel=0.01)


@_needs_fem
def test_anchor_off_the_part_is_skipped(plate_step):
    result = run_fem_check(plate_step, _plate_plan(pad_pos=(15, 50, 0)), "plate", mesh_size=1.0)
    assert result["status"] == "skipped"
    assert "pad" in result["reason"] and "position_mm" in result["reason"]


@_needs_fem
def test_contact_axis_sign_flipped_is_skipped(box_step):
    plan = _cantilever_plan([0, 0, -1])
    plan["parts"][0]["interfaces"][0]["axis"] = [1, 0, 0]  # inward on the x=-10 face
    result = run_fem_check(box_step, plan, "bar", mesh_size=1.5)
    assert result["status"] == "skipped"
    assert "fixed_end" in result["reason"]


@_needs_fem
def test_bore_axis_off_centre_is_skipped(plate_step):
    result = run_fem_check(plate_step, _plate_plan(bore_pos=(-7.5, 0, 0)), "plate", mesh_size=1.0)
    assert result["status"] == "skipped"
    assert "screw" in result["reason"] and "check position_mm/axis" in result["reason"]


# ---- required-thickness search (stubbed solve, no gmsh/skfem needed) ----


def _stub_solve(k, scale, extent=20.0, calls=None):
    """fi_p99(t) = scale * t**-k for one candidate; mimics _solve_hull's return."""

    def solve(t):
        if calls is not None:
            calls.append(t)
        fi = round(scale * t**-k, 4)
        return {
            "min_extent_mm": extent,
            "candidates": [
                {"idx": 0, "normal": [0, 0, 1], "fi_p99": fi + 1.0},
                {"idx": 1, "normal": [1, 0, 0], "fi_p99": fi},
            ],
        }

    return solve


def test_search_floor_governs_runs_one_solve():
    calls: list[float] = []
    out = fem_check.search_required_thickness(_stub_solve(2, 0.1, calls=calls), 0.4, 1.2, 2.0)
    assert out["verdict"] == "floor_governs"
    assert out["t_req_mm"] == 1.2 and out["wall_loops"] == 3
    assert len(calls) == 1
    assert out["governing_candidate"]["idx"] == 1


def test_search_thicken_finds_smallest_passing_loop_count():
    # fi = 4 * t^-2 -> passes (<= 0.5) at t >= 2.83 mm -> 8 loops of 0.4 (3.2 mm)
    out = fem_check.search_required_thickness(_stub_solve(2, 4.0), 0.4, 1.2, 2.0)
    assert out["verdict"] == "thicken"
    assert out["wall_loops"] == 8 and out["t_req_mm"] == 3.2
    assert out["converged"] is True
    passing = [r for r in out["solves"] if r["passes"]]
    assert min(r["loops"] for r in passing) == 8
    assert all(r["loops"] < 8 for r in out["solves"] if not r["passes"])
    assert len(out["solves"]) <= fem_check.MAX_SEARCH_SOLVES


def test_search_solid_insufficient():
    out = fem_check.search_required_thickness(_stub_solve(0.1, 50.0), 0.4, 1.2, 2.0)
    assert out["verdict"] == "solid_insufficient"
    assert out["t_req_mm"] is None


def test_search_skip_names_thickness():
    def solve(t):
        return {"status": "skipped", "reason": f"gmsh meshing failed at {t:g} mm: x"}

    out = fem_check.search_required_thickness(solve, 0.4, 1.2, 2.0)
    assert out["status"] == "skipped" and "1.2 mm" in out["reason"]
