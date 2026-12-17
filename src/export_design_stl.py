#!/usr/bin/env python3
"""Run a project build script and return its designed-pose mesh + feature record in memory.

`export_design_stl(script)` tessellates the script's `result` (tolerance 0.05 mm, angular
0.1 rad, build pose, never delivered) and returns one record per stage label passed to
`cq_verify.verify_boolean` / `verify_stage` during the run. Nothing is written to disk.
"""

import contextlib
import io
import os

import trimesh

import cq_verify
import preview
from freshness import script_hash
from render_preview import _load_script_result

TOLERANCE_MM = 0.05
ANGULAR_TOLERANCE = 0.1


def export_design_stl(script: str) -> dict:
    """Run `script`; return `{success, mesh, features, source_script_hash, errors}`."""
    errors = []
    skill_root = os.path.dirname(os.path.abspath(__file__))
    cq_verify.start_stage_recording()
    stderr = io.StringIO()
    try:
        with contextlib.redirect_stderr(stderr):
            result = _load_script_result(os.path.abspath(script), skill_root)
    except SystemExit:
        errors.append({"type": "script_error", "message": stderr.getvalue().strip(), "hint": ""})
        result = None
    features = cq_verify.stop_stage_recording()
    mesh = None
    if result is not None:
        verts, tris = preview._get_shape(result).tessellate(TOLERANCE_MM, ANGULAR_TOLERANCE)
        mesh = trimesh.Trimesh(
            [(v.x, v.y, v.z) for v in verts], [list(t) for t in tris], process=False
        )
    return {
        "success": not errors,
        "mesh": mesh,
        "features": None if errors else features,
        "source_script_hash": None if errors else script_hash(script),
        "errors": errors,
    }
