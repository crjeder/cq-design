import os
import re
import subprocess
import sys
import time

import cadquery as cq
import pytest
from conftest import REPO_ROOT, run_wrapper

from fillet_probe import diagnose, hint_text

PROBE = os.path.join(REPO_ROOT, "src", "fillet_probe.py")
PLATE = "import cadquery as cq\nbase = cq.Workplane('XY').box(20, 2, 10)\n"


def _probe(tmp_path, body):
    script = tmp_path / "model.py"
    script.write_text(PLATE + body)
    env = {**os.environ, "PYTHONPATH": os.path.join(REPO_ROOT, "src")}
    proc = subprocess.run(
        [sys.executable, PROBE, str(script)], capture_output=True, text=True, cwd=tmp_path, env=env
    )
    return hint_text(proc.stdout)


@pytest.mark.parametrize("op", ["fillet", "chamfer"])
def test_oversize_treatment(tmp_path, op):
    hint = _probe(tmp_path, f"result = base.edges('|Z').{op}(3)\n")
    assert re.search(r"fail alone: #0 at .*#3 at", hint)
    found = re.search(r"whole set: ([\d.]+) mm", hint)
    assert found
    passing = float(found.group(1))
    assert 0 < passing < 3
    edges = cq.Workplane("XY").box(20, 2, 10).edges("|Z")
    assert getattr(edges, op)(passing).val().isValid()


def test_failing_pair(tmp_path):
    hint = _probe(tmp_path, "result = base.edges('|Z').fillet(1.5)\n")
    assert "fail alone" not in hint
    assert "fail together: #" in hint


def test_caught_fillet_yields_nothing(tmp_path):
    body = "try:\n    base.edges('|Z').fillet(3)\nexcept Exception:\n    pass\nraise ValueError\n"
    assert _probe(tmp_path, body) == ""


def test_exhausted_budget_is_incomplete():
    seen: list[dict] = []
    report = {
        "op": "fillet",
        "stage": "failed",
        "size": 3,
        "edges": [[0, 0, 0]],
        "failing_alone": [],
        "failing_pairs": [],
        "max_radius": None,
        "complete": False,
    }
    out = diagnose(report, lambda *_: False, lambda *_: False, time.monotonic(), seen.append)
    assert out["complete"] is False
    assert seen


def _wrap(tmp_path, body, *args):
    script = tmp_path / "model.py"
    script.write_text(PLATE + body)
    return run_wrapper(script, *args)


def test_wrapper_adds_findings_without_changing_the_contract(tmp_path):
    rc, data = _wrap(
        tmp_path,
        "result = base.edges('|Z').fillet(3)\n",
        "--deliver",
        "--output-dir",
        str(tmp_path),
    )
    assert rc == 1
    assert data["success"] is False
    [err] = data["errors"]
    assert err["type"] == "fillet_failure"
    assert set(err) == {"type", "occ_class", "message", "hint"}
    assert "fail alone" in err["hint"]
    assert data["stls"] == []
    assert not list(tmp_path.glob("*.stl"))
    assert "@@cq-probe@@" not in data["stdout"]


def test_wrapper_runs_a_successful_script_once(tmp_path):
    log = tmp_path / "runs.txt"
    rc, _ = _wrap(tmp_path, f"open({str(log)!r}, 'a').write('x')\nresult = base\n")
    assert rc == 0
    assert log.read_text() == "x"


def test_kernel_crash_names_the_call(tmp_path):
    body = (
        "import os\nimport cadquery.occ_impl.shapes as s\n"
        "s.BRepFilletAPI_MakeFillet = lambda *a: os._exit(139)\n"
        "result = base.edges('|Z').fillet(1)\n"
    )
    rc, data = _wrap(tmp_path, body)
    assert rc == 1
    [err] = data["errors"]
    assert err["type"] == "native_crash"
    assert "died inside fillet size 1 mm on 4 edge(s)" in err["hint"]
