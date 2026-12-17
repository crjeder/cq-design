"""B-rep measurements, the declarative CHECKS evaluator used by run_model_shim.py, and a CLI.

    measure_brep.py measure <script> --kind distance|radius|diameter|bbox|volume|area
                    [--a x,y,z] [--b x,y,z] [--part UID]

--a/--b pick the face nearest a build-pose point (never an index). Prints one JSON object.
"""

import argparse
import json
import os
import runpy
import sys
import tempfile


def _shape(x):
    return x.val() if hasattr(x, "val") else x


def min_distance(a, b) -> float:
    return float(_shape(a).distance(_shape(b)))


def intersection_volume(a, b) -> float:
    return float(_shape(a).intersect(_shape(b)).Volume())


def volume(a) -> float:
    return float(_shape(a).Volume())


def _fmt(lo, hi) -> str:
    return f"[{'-inf' if lo is None else lo}, {'inf' if hi is None else hi}]"


def _evaluate(c: dict, ns: dict):
    """Return (measured, lo, hi, unit) for one check; raises KeyError/ValueError on bad input."""
    kind = c["kind"]
    if kind == "clearance":
        lo, hi = c.get("min"), c.get("max")
        return min_distance(ns[c["a"]], ns[c["b"]]), lo, hi, "mm"
    if kind == "overlap":
        return intersection_volume(ns[c["a"]], ns[c["b"]]), None, c.get("max", 1e-3), "mm3"
    if kind == "volume":
        lo, hi = c.get("min"), c.get("max")
        return volume(ns[c["part"]]), lo, hi, "mm3"
    raise ValueError(f"unknown kind {kind!r} (use clearance, overlap or volume)")


def run_checks(checks, ns: dict) -> list[dict]:
    """Evaluate CHECKS against the script namespace; return one dict per failed check."""
    failed = []
    for i, c in enumerate(checks or []):
        name = str(c.get("name", f"check{i}")) if isinstance(c, dict) else f"check{i}"
        try:
            measured, lo, hi, unit = _evaluate(c, ns)
        except Exception as exc:  # bad name/kind/shape must warn, never crash the build
            failed.append({"name": name, "message": f"check {name!r} could not run: {exc!r}"})
            continue
        if (lo is not None and measured < lo) or (hi is not None and measured > hi):
            failed.append(
                {
                    "name": name,
                    "message": f"check {name!r} ({c['kind']}) measured {measured:.4g} {unit}, "
                    f"allowed {_fmt(lo, hi)} {unit}",
                }
            )
    return failed


def _fail(kind: str, etype: str, message: str, hint: str) -> int:
    print(
        json.dumps(
            {
                "success": False,
                "kind": kind,
                "value": None,
                "unit": None,
                "errors": [{"type": etype, "message": message, "hint": hint}],
            }
        )
    )
    return 1


def _point(text: str) -> tuple[float, float, float]:
    x, y, z = (float(v) for v in text.split(","))
    return x, y, z


def _nearest_face(shape, pt):
    import cadquery as cq

    v = cq.Vertex.makeVertex(*pt)
    # nearest face; a point on an edge shared by several faces goes to the largest
    return min(shape.Faces(), key=lambda f: (round(f.distance(v), 6), -f.Area()))


def _face_info(face) -> dict:
    c = face.Center()
    return {"surface": face.geomType(), "area_mm2": face.Area(), "center": [c.x, c.y, c.z]}


def _radius(face) -> float:
    from OCP.BRepAdaptor import BRepAdaptor_Surface

    surf = BRepAdaptor_Surface(face.wrapped)
    kind = face.geomType()
    if kind == "CYLINDER":
        return surf.Cylinder().Radius()
    if kind == "SPHERE":
        return surf.Sphere().Radius()
    raise ValueError(
        f"the picked face is {kind}, not a cylinder or sphere; pick a point on the curved wall"
    )


def _load_shape(script: str, part: str | None):
    script = os.path.abspath(script)
    here = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            ns = runpy.run_path(script, init_globals={"__file__": script})
        finally:
            os.chdir(here)
    result = ns.get("result")
    if result is None:
        raise ValueError("the script defines no `result`")
    if isinstance(result, dict):
        if part is None:
            raise ValueError(f"result is a dict of unions; pass --part (one of {sorted(result)})")
        result = result[part]
    return _shape(result)


def measure_cli(args) -> int:
    kind = args.kind
    try:
        shape = _load_shape(args.script, args.part)
        picked = []
        value: object
        if kind == "bbox":
            bb = shape.BoundingBox()
            value, unit = {"x_mm": bb.xlen, "y_mm": bb.ylen, "z_mm": bb.zlen}, "mm"
        elif kind == "volume":
            value, unit = shape.Volume(), "mm3"
        elif kind == "area" and not args.a:
            value, unit = shape.Area(), "mm2"
        else:
            if not args.a:
                raise ValueError(f"--kind {kind} needs --a x,y,z")
            fa = _nearest_face(shape, _point(args.a))
            picked.append(_face_info(fa))
            if kind == "area":
                value, unit = fa.Area(), "mm2"
            elif kind in ("radius", "diameter"):
                value, unit = _radius(fa) * (2 if kind == "diameter" else 1), "mm"
            else:
                if not args.b:
                    raise ValueError("--kind distance needs --a and --b")
                fb = _nearest_face(shape, _point(args.b))
                picked.append(_face_info(fb))
                value, unit = fa.distance(fb), "mm"
    except Exception as exc:
        return _fail(
            kind, "measure_error", str(exc), "check the script runs, --part and the x,y,z points"
        )
    print(
        json.dumps(
            {
                "success": True,
                "kind": kind,
                "value": value,
                "unit": unit,
                "faces": picked,
                "errors": [],
            }
        )
    )
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("measure")
    m.add_argument("script")
    m.add_argument(
        "--kind",
        required=True,
        choices=["distance", "radius", "diameter", "bbox", "volume", "area"],
    )
    m.add_argument("--a", help="x,y,z build-pose point; picks the nearest face")
    m.add_argument("--b", help="second point (distance)")
    m.add_argument("--part", help="union id when result is a dict")
    args = ap.parse_args(argv)
    return measure_cli(args)


if __name__ == "__main__":
    sys.exit(main())
