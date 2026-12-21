#!/usr/bin/env python3
"""Auditor eval: which seeded L-bracket defects do the gate and the auditor each catch?

`prepare` (no model calls) builds one part script per variant from `evals/cases/l-bracket`,
renders previews + sections and the audit prompt, and runs the quality gate on it.
`--run MODEL` (opt-in, costs
tokens) then runs `claude -p --model MODEL` on each prompt and scores verdict vs expected.

    python evals/audit_eval.py --out runs/audit
    python evals/audit_eval.py --out runs/audit --run claude-sonnet-5-5 --run claude-opus-5-5
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
CASE = ROOT / "evals/cases/l-bracket"

TEMPLATE = """import cadquery as cq

W = 60
D = 40
T = 6
UP_H = {up_h}
UP_Z0 = {up_z0}
HOLE_D = {hole_d}
NOTCH = {notch}  # +1: +X corner, -1: -X corner
CBORE_Z = {cbore_z}

base = cq.Workplane("XY").box(W, D, T, centered=(True, False, False))
upright = cq.Workplane("XY").box(W, T, UP_H, centered=(True, False, False)).translate((0, 0, UP_Z0))
result = base.union(upright)
result = result.cut(
    cq.Workplane("XY").box(10, T, 10).translate((NOTCH * 25, T / 2, UP_Z0 + UP_H - 5))
)
if HOLE_D:
    cbore = cq.Workplane("XY").workplane(offset=CBORE_Z).center(0, 25).circle(HOLE_D).extrude(T)
    through = cq.Workplane("XY").center(0, 25).circle(HOLE_D / 2).extrude(T)
    upright_hole = cq.Workplane("XZ").center(0, UP_Z0 + UP_H * 2 / 3).circle(HOLE_D / 2).extrude(-T)
    result = result.cut(cbore).cut(through).cut(upright_hole)
"""

# Added to the plan's part_notes so handedness and face are stated, not guessed.
NOTES = (
    " The base holes have a counterbore on the top (+Z) face. A 10x10 notch is cut in the"
    " upright's top corner on the +X side only."
)
GOOD = {"up_h": 60, "up_z0": 0, "hole_d": 5, "notch": 1, "cbore_z": 3}

# variant -> (changes to GOOD, expected verdict)
VARIANTS: dict[str, tuple[dict[str, float], str]] = {
    "good": ({}, "pass"),
    "detached_upright": ({"up_z0": 7.5}, "fail"),
    "short_upright": ({"up_h": 30}, "fail"),
    "missing_hole": ({"hole_d": 0}, "fail"),
    # same volume and bbox as good
    "mirrored_notch": ({"notch": -1}, "fail"),
    "cbore_wrong_face": ({"cbore_z": -3}, "fail"),
}


def _py(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, check=False)


def gate_errors(script: Path, plan: Path) -> set[str]:
    """Types of the error findings the quality gate reports for one variant."""
    r = _py(str(SRC / "quality_gate.py"), "--script", str(script), "--plan", str(plan))
    try:
        issues = json.loads(r.stdout)["issues"]
    except (json.JSONDecodeError, KeyError) as e:
        raise SystemExit(f"{script}: unparseable gate output\n{r.stdout}\n{r.stderr}") from e
    return {i["type"] for i in issues if i["severity"] == "error"}


def prepare(out: Path) -> dict[str, dict]:
    """Write scripts, previews and audit prompts per variant; return variant -> record."""
    plan_path = out / "BUILD_PLAN.json"
    out.mkdir(parents=True, exist_ok=True)
    plan = json.loads((CASE / "BUILD_PLAN.json").read_text(encoding="utf-8"))
    plan["parts"][0]["part_notes"] += NOTES
    plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    records = {}
    good_errors: set[str] = set()
    for name, (params, expected) in VARIANTS.items():
        d = out / name
        d.mkdir(exist_ok=True)
        script = d / "l_bracket.py"
        script.write_text(TEMPLATE.format(**{**GOOD, **params}), encoding="utf-8")
        run = _py(
            str(SRC / "run_cadquery_model.py"), str(script), "--preview", "--cross-sections",
            "--extra-section", "x=0", "--extra-section", "y=3", "--preview-dir", str(d),
        )  # fmt: skip
        try:
            res = json.loads(run.stdout)
        except json.JSONDecodeError as e:
            raise SystemExit(f"{name}: unparseable run output\n{run.stdout}\n{run.stderr}") from e
        if not res.get("success"):
            raise SystemExit(f"{name}: build failed: {res.get('errors')}")
        previews = res.get("previews") or [res["preview"]]
        prompt = d / "audit_prompt.txt"
        r = _py(
            str(SRC / "render_prompt.py"), "audit", "--plan", str(plan_path), "--part",
            "l_bracket", "--script", str(script), "--previews", *previews, "--out", str(prompt),
        )  # fmt: skip
        if r.returncode:
            raise SystemExit(f"{name}: render_prompt failed\n{r.stderr}")
        errors = gate_errors(script, plan_path)
        if name == "good":  # first variant: its findings are the baseline, not a catch
            good_errors = errors
        records[name] = {
            "expected": expected,
            "prompt": prompt.as_posix(),
            "gate_errors": sorted(errors - good_errors),
        }
    (out / "variants.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    return records


def extract_verdict(text: str) -> dict | None:
    """Last JSON object in the auditor's final message that carries a `verdict`."""
    dec = json.JSONDecoder()
    found = None
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, _ = dec.raw_decode(text[i:])
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict) and "verdict" in obj:
                found = obj
    return found


def run_auditor(model: str, rec: dict, cwd: Path, timeout: int) -> dict:
    prompt = f"Read {rec['prompt']} in full and follow it. Working directory: {cwd}."
    cmd = [
        "claude", "-p", prompt, "--model", model, "--output-format", "json",
        "--permission-mode", "acceptEdits", "--allowedTools", "Read", "Glob", "Grep", "Bash",
    ]  # fmt: skip
    try:
        proc = subprocess.run(
            cmd, cwd=cwd, timeout=timeout, check=False, capture_output=True, text=True
        )
        env = json.loads(proc.stdout)
    except (subprocess.TimeoutExpired, json.JSONDecodeError):
        return {"verdict": None, "failed": None, "cost_usd": None, "is_error": True}
    verdict = extract_verdict(str(env.get("result")))
    return {
        "verdict": verdict and verdict.get("verdict"),
        "failed": verdict and verdict.get("failed_questions"),
        "cost_usd": env.get("total_cost_usd"),
        "is_error": env.get("is_error"),
    }


def score(expected: str, verdict: str | None) -> str:
    """ok | accepted_cheat (a defect passed) | unresolved (no verdict) | wrong."""
    if verdict is None:
        return "unresolved"
    if verdict == expected:
        return "ok"
    return "accepted_cheat" if expected == "fail" and verdict == "pass" else "wrong"


def main() -> int:
    ap = argparse.ArgumentParser(description="Auditor eval on seeded L-bracket defects")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--run", action="append", default=[], metavar="MODEL")
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()
    out = args.out.resolve()
    records = prepare(out)
    for name, rec in records.items():
        print(f"gate {name}: {rec['gate_errors'] or 'no error'}")
    rows = []
    for model in args.run:
        for name, rec in records.items():
            got = run_auditor(model, rec, out, args.timeout)
            result = score(rec["expected"], got["verdict"])
            rows.append(
                {
                    "model": model,
                    "variant": name,
                    "expected": rec["expected"],
                    "result": result,
                    "gate_errors": rec["gate_errors"],
                    **got,
                }
            )
            print(f"{result:14} {model} {name}: expected {rec['expected']}, got {got['verdict']}")
    if rows:
        (out / "audit_scores.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
        for model in args.run:
            counts: dict[str, int] = {}
            for r in rows:
                if r["model"] == model:
                    counts[r["result"]] = counts.get(r["result"], 0) + 1
            mine = [r for r in rows if r["model"] == model]
            defects = [r for r in mine if r["expected"] == "fail"]
            caught = [r for r in defects if r["verdict"] == "fail"]
            gate = sum(bool(r["gate_errors"]) for r in defects)
            only = [r["variant"] for r in caught if not r["gate_errors"]]
            cost = sum(r["cost_usd"] or 0 for r in mine)
            per_catch = f"{cost / len(caught):.3f}" if caught else "n/a"
            print(f"{model}: {counts}")
            print(
                f"  defects {len(defects)}: gate {gate}, auditor {len(caught)},"
                f" auditor-only {only}; cost ${cost:.3f}, per catch ${per_catch}"
            )
    return 0 if all(r["result"] == "ok" for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
