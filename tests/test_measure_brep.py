import json
import os
import subprocess
import sys
from pathlib import Path

from conftest import run_wrapper as run

SRC = Path(__file__).resolve().parent.parent / "src"
CUBE = "import cadquery as cq\nresult = cq.Workplane('XY').box(20, 20, 20, centered=False)\n"
BORE = (
    "import cadquery as cq\n"
    "result = cq.Workplane('XY').box(20, 20, 20, centered=False).faces('>Z')"
    ".workplane().center(10, 10).hole(8)\n"
)


def _measure(tmp_path, code, *args):
    script = tmp_path / "m.py"
    script.write_text(code)
    env = {**os.environ, "PYTHONPATH": str(SRC)}
    p = subprocess.run(
        [sys.executable, str(SRC / "measure_brep.py"), "measure", str(script), *args],
        capture_output=True,
        text=True,
        env=env,
    )
    return p.returncode, json.loads(p.stdout)


def test_volume_and_bbox(tmp_path):
    rc, d = _measure(tmp_path, CUBE, "--kind", "volume")
    assert rc == 0 and abs(d["value"] - 8000) < 1e-6 and d["unit"] == "mm3"
    rc, d = _measure(tmp_path, CUBE, "--kind", "bbox")
    assert d["value"] == {"x_mm": 20.0, "y_mm": 20.0, "z_mm": 20.0}


def test_distance_top_bottom(tmp_path):
    rc, d = _measure(tmp_path, CUBE, "--kind", "distance", "--a", "10,10,20", "--b", "10,10,0")
    assert rc == 0 and abs(d["value"] - 20.0) < 1e-6
    assert d["faces"][0]["surface"] == "PLANE"


def test_bore_radius_diameter(tmp_path):
    rc, d = _measure(tmp_path, BORE, "--kind", "radius", "--a", "14,10,10")
    assert rc == 0 and abs(d["value"] - 4.0) < 1e-6
    rc, d = _measure(tmp_path, BORE, "--kind", "diameter", "--a", "14,10,10")
    assert abs(d["value"] - 8.0) < 1e-6


def test_radius_on_plane_fails(tmp_path):
    rc, d = _measure(tmp_path, CUBE, "--kind", "radius", "--a", "10,10,20")
    assert rc == 1 and not d["success"] and "PLANE" in d["errors"][0]["message"]


def test_no_result_fails(tmp_path):
    rc, d = _measure(tmp_path, "x = 1\n", "--kind", "volume")
    assert rc == 1 and d["errors"][0]["type"] == "measure_error"


def test_validate_geometry_is_exact(tmp_path):
    script = tmp_path / "c.py"
    script.write_text(CUBE)
    rc, data = run(script)
    g = data["geometry"]
    assert g["bbox"] == {"x_mm": 20.0, "y_mm": 20.0, "z_mm": 20.0}
    assert g["volume_cm3"] == 8.0
