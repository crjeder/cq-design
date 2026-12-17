"""B-rep measurements and the declarative CHECKS evaluator used by run_model_shim.py."""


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
