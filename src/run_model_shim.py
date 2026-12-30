"""
Shim: execute a CadQuery model script and auto-export the `result` variable.

Called by run_cadquery_model.py as:
    python run_model_shim.py path/to/model.py

The wrapper sets cwd to a private temp dir before invoking this shim, so the
exported STL lands there where the wrapper can find it. Every other result goes back as a
`@@cq-shim@@ {"<key>": <value>}` line on stdout (keys `timing`, `checks`, `brep`, `deliver`,
`api_error`),
which the wrapper parses and strips; no sidecar JSON file is written.
"""

import difflib
import glob
import inspect
import json
import os
import re
import runpy
import sys
import time
import traceback

from units import KEEP_OUT_KEY

MARKER = "@@cq-shim@@ "

_API_ERRORS = (AttributeError, TypeError, NameError, ImportError)
_API_HINT = (
    "Python API error, not a geometry failure: check the names, argument types and keywords "
    "of the failing call"
)
_LIBRARIES = ("cadquery", "blocks")


def _emit(key: str, value: object) -> None:
    print("\n" + MARKER + json.dumps({key: value}), flush=True)


def _suggest(obj: object, name: str) -> str | None:
    """Close public names on a cadquery/blocks object or module, as a hint."""
    owner = (
        obj.__name__ if inspect.ismodule(obj) else getattr(obj, "__module__", type(obj).__module__)
    )
    if str(owner).split(".")[0] not in _LIBRARIES:
        return None
    close = difflib.get_close_matches(name, [n for n in dir(obj) if not n.startswith("_")])
    return f"no such name '{name}'; did you mean: {', '.join(close)}" if close else None


def _signature(qualname: str) -> str | None:
    """The installed signature of a cadquery/blocks callable, found by its qualified name."""
    loaded = sorted(m for m in sys.modules if m.startswith("blocks."))
    for module in (*_LIBRARIES, *loaded):
        target: object = sys.modules.get(module)
        for part in qualname.split("."):
            target = getattr(target, part, None)
        if not callable(target):
            continue
        sig = inspect.signature(target)
        params = [
            p.replace(annotation=p.empty) for p in sig.parameters.values() if p.name != "self"
        ]
        shown = sig.replace(parameters=params, return_annotation=sig.empty)
        return f"the installed signature is {qualname}{shown}"
    return None


def _library_hint(exc: BaseException) -> str | None:
    text = str(exc)
    if isinstance(exc, AttributeError) and exc.name:
        return _suggest(exc.obj, exc.name)
    if isinstance(exc, ImportError):
        m = re.match(r"cannot import name '(\w+)'", text)
        return _suggest(sys.modules[exc.name], m[1]) if m and exc.name in sys.modules else None
    if isinstance(exc, TypeError):
        m = re.match(r"([\w.]+)\(\) (?:got|missing|takes) ", text)
        return _signature(m[1]) if m else None
    return None


def _api_error(exc: BaseException, script_path: str) -> dict:
    try:
        hint = _library_hint(exc)
    except Exception:  # a failed lookup must never replace the script's own exception
        hint = None
    error: dict = {
        "type": "api_error",
        # OCP binding TypeErrors list every overload over many lines
        "message": f"{type(exc).__name__}: {exc}"[:500],
        "hint": hint or _API_HINT,
    }
    lines = [f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename == script_path]
    if lines:
        error["line"] = lines[-1]
    return error


def main() -> None:
    script_path = sys.argv[1]

    # Cold OCC import, for attempt telemetry; the script's own import then hits the cache.
    started = time.perf_counter()
    import cadquery  # noqa: F401

    _emit("timing", {"cadquery_import_ms": round((time.perf_counter() - started) * 1000)})

    # Run the model script.  runpy sets __file__ correctly so relative paths
    # inside the script (e.g. reading a companion CSV) resolve as expected.
    try:
        ns = runpy.run_path(script_path, init_globals={"__file__": script_path})
    except _API_ERRORS as exc:
        _emit("api_error", _api_error(exc, script_path))
        raise

    if ns.get("CHECKS"):
        from measure_brep import run_checks

        failed = run_checks(ns["CHECKS"], ns)
        if failed:
            _emit("checks", failed)

    result = ns.get("result")
    if result is None:
        # Script exports its own files or has no geometry -- nothing to do.
        return

    stem = os.path.splitext(os.path.basename(script_path))[0]
    bodies = (
        {uid: wp for uid, wp in result.items() if uid != KEEP_OUT_KEY}
        if isinstance(result, dict)
        else {stem: result}
    )
    # BRepCheck every body; the wrapper turns non-empty lists into invalid_brep errors.
    from blocks.imported import brep_statuses  # noqa: TID251
    from mesh_gate import mesh_gate_error

    checks = {}
    exact = {}
    for uid, wp in bodies.items():
        shape = wp.val() if hasattr(wp, "val") else wp
        checks[uid] = brep_statuses(shape.wrapped)
        if not checks[uid]:
            bb = shape.BoundingBox()
            exact[uid] = {"bbox": [bb.xlen, bb.ylen, bb.zlen], "volume_mm3": shape.Volume()}
        # grader-equivalent STEP mesh gate, only meaningful on a BRep-valid body
        if not checks[uid]:
            reason = mesh_gate_error(shape.wrapped)
            if reason:
                checks[uid] = [f"Mesh: {reason}"]
    _emit("brep", checks)
    _emit("geometry", exact)

    # --deliver without --print-rotate: write the delivery formats from this load instead of
    # having the wrapper import the script a second time. The wrapper reads the `deliver` record.
    # An invalid body is never delivered.
    if os.environ.get("CQ_DELIVER_FORMATS") and not any(checks.values()):
        from exporters import export_loaded

        manifest: dict[str, object]
        try:
            paths = export_loaded(
                result,
                stem,
                os.environ["CQ_DELIVER_FORMATS"].split(","),
                os.environ["CQ_DELIVER_DIR"],
            )
            manifest = {"paths": paths}
        except Exception as exc:
            manifest = {"error": str(exc)}
        _emit("deliver", manifest)

    # Skip auto-export if the script already wrote an STL itself.
    if glob.glob("*.stl") or glob.glob("*.STL"):
        return

    import cadquery as cq

    # A multi-union part sets `result` to a dict {union_id: Workplane}; export one STL per
    # union so the wrapper validates each body. A plain Workplane keeps the script-stem name.
    # The reserved `keep_out` key (declared keep-out zones) is never a union and is skipped
    # here -- it is validated by the whole-model keep-out check, not the per-part wrapper.
    if isinstance(result, dict):
        for uid, wp in result.items():
            if uid == KEEP_OUT_KEY:
                continue
            cq.exporters.export(wp, f"{uid}.stl")
    else:
        cq.exporters.export(result, f"{stem}.stl")


if __name__ == "__main__":
    main()
