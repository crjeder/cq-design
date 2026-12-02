"""Eval corpus sanity: every case is self-contained and its plan validates.

No CadQuery needed (plan validation + STL bbox via trimesh).
"""

import json
from pathlib import Path

import pytest
import trimesh

from plan import validate_plan

CASES_DIR = Path(__file__).parent.parent / "evals" / "cases"
CASES = sorted(p.name for p in CASES_DIR.iterdir() if p.is_dir())
CATEGORIES = {"missing_dimension", "conflicting_constraint", "unstated_frame", "unstated_fit_load"}


def _meta(case):
    return json.loads((CASES_DIR / case / "case.json").read_text(encoding="utf-8"))


def _full(cases):
    return [c for c in cases if not _meta(c).get("expect", {}).get("ask")]


def test_corpus_has_about_ten_cases():
    assert 8 <= len(CASES) <= 20


@pytest.mark.parametrize("case", CASES)
def test_case_is_self_contained(case):
    d = CASES_DIR / case
    assert (d / "request.md").read_text(encoding="utf-8").strip()
    if _meta(case).get("expect", {}).get("ask"):
        return  # under-specified: no single correct plan or golden
    assert (d / "BUILD_PLAN.json").is_file()
    meta = json.loads((d / "case.json").read_text(encoding="utf-8"))
    assert meta["tolerance_mm"] > 0
    goldens = list((d / "golden").glob("*.stl"))
    assert goldens, f"{case} has no golden mesh"
    plan = json.loads((d / "BUILD_PLAN.json").read_text(encoding="utf-8"))
    assert meta["expected_parts"] == len(plan["parts"])
    part_ids = {p["id"] for p in plan["parts"]}
    assert {g.stem for g in goldens} == part_ids


@pytest.mark.parametrize("case", CASES)
def test_expect_block_is_valid(case):
    expect = _meta(case).get("expect")
    if expect is None:
        return
    assert isinstance(expect["ask"], bool)
    if expect["ask"]:
        assert expect["category"] in CATEGORIES
    else:
        assert expect.get("category") is None


def test_ask_cases_cover_each_category_once_and_controls_exist():
    expects = [e for c in CASES if (e := _meta(c).get("expect"))]
    assert sorted(e["category"] for e in expects if e["ask"]) == sorted(CATEGORIES)
    assert sum(1 for e in expects if not e["ask"]) >= 2


@pytest.mark.parametrize("case", CASES)
def test_case_plan_validates(case):
    if case not in _full(CASES):
        pytest.skip("under-specified case has no plan")
    errors = validate_plan(str(CASES_DIR / case / "BUILD_PLAN.json"))
    assert errors == [], f"{case}: {errors}"


@pytest.mark.parametrize("case", CASES)
def test_golden_bbox_matches_plan_dimensions(case):
    if case not in _full(CASES):
        pytest.skip("under-specified case has no golden")
    d = CASES_DIR / case
    plan = json.loads((d / "BUILD_PLAN.json").read_text(encoding="utf-8"))
    tol = json.loads((d / "case.json").read_text(encoding="utf-8"))["tolerance_mm"]
    for part in plan["parts"]:
        mesh = trimesh.load(d / "golden" / f"{part['id']}.stl")
        extents = sorted(mesh.extents)
        dims = part["dimensions"]
        declared = sorted([dims["w_mm"], dims["d_mm"], dims["h_mm"]])
        for got, want in zip(extents, declared, strict=True):
            assert abs(got - want) <= max(tol, 0.5), (
                f"{case}/{part['id']}: golden extents {extents} vs declared {declared}"
            )
