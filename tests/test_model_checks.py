import os

from conftest import run_wrapper as run

PREAMBLE = """import cadquery as cq
tub = cq.Workplane('XY').box(20, 20, 10)
lid = cq.Workplane('XY').box(20, 20, 2).translate((0, 0, 6.05))
result = tub.union(lid.translate((40, 0, 0)))
"""


def _run(tmp_path, checks):
    script = tmp_path / "m.py"
    script.write_text(PREAMBLE + f"CHECKS = {checks!r}\n")
    return run(script)


def _failed(data):
    return [e for e in data["errors"] if e["type"] == "check_failed"]


def test_clearance_fail_is_warning(tmp_path):
    # gap between tub top (z=5) and lid bottom (z=5.05) is 0.05
    rc, data = _run(
        tmp_path,
        [
            {
                "kind": "clearance",
                "name": "lid_gap",
                "a": "lid",
                "b": "tub",
                "min": 0.15,
                "max": 0.25,
            }
        ],
    )
    assert rc == 0 and data["success"] is True
    f = _failed(data)
    assert len(f) == 1 and "lid_gap" in f[0]["message"]


def test_clearance_pass(tmp_path):
    rc, data = _run(
        tmp_path,
        [{"kind": "clearance", "name": "g", "a": "lid", "b": "tub", "min": 0.01, "max": 0.1}],
    )
    assert rc == 0 and not _failed(data)


def test_overlap_and_volume(tmp_path):
    _, data = _run(
        tmp_path,
        [
            {"kind": "overlap", "name": "no_overlap", "a": "lid", "b": "tub"},
            {"kind": "volume", "name": "vol", "part": "tub", "min": 4000, "max": 3999},
        ],
    )
    names = [e["message"] for e in _failed(data)]
    assert len(names) == 1 and "vol" in names[0]


def test_bad_check_warns_not_crashes(tmp_path):
    rc, data = _run(
        tmp_path,
        [
            {"kind": "clearance", "name": "x", "a": "nope", "b": "tub", "min": 0},
            {"kind": "weird", "name": "y"},
        ],
    )
    assert rc == 0 and data["success"] is True and len(_failed(data)) == 2


def test_no_checks_unchanged(tmp_path):
    script = tmp_path / "m.py"
    script.write_text(PREAMBLE)
    rc, data = run(script)
    assert rc == 0 and not _failed(data)


def test_builder_prompt_has_no_loosening_rule():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "prompts", "builder.md"), encoding="utf-8") as f:
        text = f.read()
    assert "never loosen" in text.lower()
