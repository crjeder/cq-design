"""export_design_stl.py: in-memory mesh + feature records from a build script."""

from export_design_stl import export_design_stl

TWO_STAGE = """
import cadquery as cq
from cq_verify import verify_boolean, verify_stage
base = cq.Workplane("XY").box(40, 30, 10)
base = verify_stage(base, "base_shape", bbox=(-20, 20, -15, 15, -5, 5))
result = verify_boolean(base, base.cut(cq.Workplane("XY").box(6, 6, 20)), "cut", "hole")
"""


def _run(tmp_path, source):
    script = tmp_path / "part.py"
    script.write_text(source)
    return export_design_stl(str(script))


def test_export_returns_mesh_and_features_without_writing_files(tmp_path):
    data = _run(tmp_path, TWO_STAGE)
    assert data["success"] and data["errors"] == []
    assert len(data["mesh"].faces) > 0
    assert [f["name"] for f in data["features"]] == ["base_shape", "hole"]
    assert data["source_script_hash"]
    assert [p.name for p in tmp_path.iterdir()] == ["part.py"]


def test_missing_result_fails(tmp_path):
    data = _run(tmp_path, "import cadquery as cq\nx = 1\n")
    assert not data["success"] and data["mesh"] is None
    assert "result" in data["errors"][0]["message"]


def test_dict_result_is_one_compound(tmp_path):
    src = (
        "import cadquery as cq\n"
        "result = {'a': cq.Workplane('XY').box(10,10,10),"
        " 'b': cq.Workplane('XY').transformed(offset=(30,0,0)).box(10,10,10)}\n"
    )
    assert _run(tmp_path, src)["mesh"].bounds[1][0] > 30
