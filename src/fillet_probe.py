"""
Diagnose the fillet or chamfer that makes a part script fail.

Called by run_cadquery_model.py as `python fillet_probe.py <script.py>`, in its own process so
an OCC crash or a hang cannot take the wrapper's JSON with it. Prints cumulative
`@@cq-probe@@ {json}` lines on stdout; the last complete one is the result (`{}` = nothing).
"""

import itertools
import json
import re
import runpy
import sys
import time
from collections.abc import Callable

MARKER = "@@cq-probe@@ "
# ponytail: fixed budget, no flag until a real part needs one
BUDGET_S = 60.0
_TOL_MM = 0.05
_LIST_CAP = 20
_LINE_RE = re.compile("^" + MARKER + r"(.*)$", re.M)


def _emit(report: dict) -> None:
    print("\n" + MARKER + json.dumps(report), flush=True)


def diagnose(
    report: dict,
    trial: Callable[[list[int], float], bool],
    adjacent: Callable[[int, int], bool],
    deadline: float,
    emit: Callable[[dict], None] = _emit,
) -> dict:
    """Fill `report` with the failing edges, size and pairs. `trial(indices, size)` builds the
    treatment on those edges and says whether it gave a valid solid."""
    size = report["size"]
    everything = list(range(len(report["edges"])))
    passing = []
    emit(report)
    for i in everything:
        if time.monotonic() >= deadline:
            return report
        if trial([i], size):
            passing.append(i)
        else:
            report["failing_alone"].append(i)
            emit(report)
    lo, hi = 0.0, size
    while hi - lo > _TOL_MM:
        if time.monotonic() >= deadline:
            return report
        mid = round((lo + hi) / 2, 3)
        if trial(everything, mid):
            lo = report["max_radius"] = mid
            emit(report)
        else:
            hi = mid
    for i, j in sorted(itertools.combinations(passing, 2), key=lambda p: not adjacent(*p)):
        if time.monotonic() >= deadline:
            return report
        if not trial([i, j], size):
            report["failing_pairs"].append([i, j])
            emit(report)
    report["complete"] = True
    emit(report)
    return report


def hint_text(stdout: str) -> str:
    """The probe's last complete report line as hint prose; "" when it found nothing."""
    report: dict = {}
    for line in _LINE_RE.findall(stdout):
        try:
            report = json.loads(line)
        except ValueError:  # cut off mid-write by a crash
            continue
    if not report:
        return ""

    def listed(items: list) -> str:
        more = f" (+{len(items) - _LIST_CAP} more)" if len(items) > _LIST_CAP else ""
        return ", ".join(items[:_LIST_CAP]) + more

    def edge(i: int) -> str:
        return f"#{i} at {tuple(report['edges'][i])}"

    everything = range(len(report["edges"]))
    head = f"{report['op']} size {report['size']:g} mm on {len(report['edges'])} edge(s)"
    if report["stage"] == "calling":
        return f"the process died inside {head}: {listed([edge(i) for i in everything])}"

    alone = report["failing_alone"]
    pairs = report["failing_pairs"]
    parts = [f"{head} failed (edge index and midpoint)"]
    if alone:
        parts.append(f"fail alone: {listed([edge(i) for i in alone])}")
    if pairs:
        parts.append(f"fail together: {listed([f'{edge(i)} + {edge(j)}' for i, j in pairs])}")
    if report["max_radius"] is not None:
        parts.append(f"largest passing size for the whole set: {report['max_radius']:g} mm")
    if not report["complete"]:
        parts.append("diagnosis incomplete")
    parts.append("change only the edges at fault, do not shrink every edge")
    return "; ".join(parts)


def _probe(script_path: str) -> None:
    from cadquery.occ_impl.shapes import Mixin3D

    failed: list = []  # (exception, op, size, length2, solid, edges)
    originals: dict[str, Callable] = {"fillet": Mixin3D.fillet, "chamfer": Mixin3D.chamfer}

    def report_for(op, size, edges, stage):
        return {
            "op": op,
            "stage": stage,
            "size": size,
            "edges": [[round(c, 2) for c in e.positionAt(0.5).toTuple()] for e in edges],
            "failing_alone": [],
            "failing_pairs": [],
            "max_radius": None,
            "complete": False,
        }

    def build(op, solid, size, length2, edges):
        args = (size,) if op == "fillet" else (size, length2)
        return originals[op](solid, *args, edges)

    def call(op, solid, size, length2, edge_list):
        edges = list(edge_list)
        _emit(report_for(op, size, edges, "calling"))  # names the call if the kernel crashes
        try:
            out = build(op, solid, size, length2, edges)
        except Exception as exc:
            failed.append((exc, op, size, length2, solid, edges))
            _emit({})
            raise
        _emit({})
        return out

    # CadQuery passes the edge list positionally, so the parameter name is free.
    def fillet(self, radius, edges):
        return call("fillet", self, radius, None, edges)

    def chamfer(self, length, length2, edges):
        return call("chamfer", self, length, length2, edges)

    Mixin3D.fillet = fillet  # type: ignore[method-assign, assignment]
    Mixin3D.chamfer = chamfer  # type: ignore[method-assign, assignment]
    try:
        runpy.run_path(script_path, init_globals={"__file__": script_path})
        return
    except Exception as exc:
        chain: list = []
        cause: BaseException | None = exc
        while cause is not None and cause not in chain:
            chain.append(cause)
            cause = cause.__cause__ or cause.__context__
    # A failure the script caught itself is not why the run failed.
    hit = next((f for f in failed if f[0] in chain), None)
    if hit is None:
        return
    _, op, size, length2, solid, edges = hit

    def trial(indices, s):
        try:
            scaled = length2 * s / size if length2 else length2
            return build(op, solid, s, scaled, [edges[i] for i in indices]).isValid()
        except Exception:  # a failure is the result being measured
            return False

    def adjacent(i, j):
        return any(u.isSame(v) for u in edges[i].Vertices() for v in edges[j].Vertices())

    diagnose(report_for(op, size, edges, "failed"), trial, adjacent, time.monotonic() + BUDGET_S)


if __name__ == "__main__":
    _probe(sys.argv[1])
