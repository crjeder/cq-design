#!/usr/bin/env python3
"""Show what changed on a part since the user last saw it.

Compares the script's current build-pose geometry with the mesh stored at the previous run
(`build/diff_baseline/<name>.stl`), writes `preview/<name>_diff.png` and `.glb` when it
changed, and makes the current geometry the new baseline. The baseline is a mesh, not an
old source: a step script takes its dimensions from the current BUILD_PLAN.json.

Usage:
    python3 part_diff.py build/plate.py             # stage checkpoint
    python3 part_diff.py build/plate.py --accept    # also marks the script `accepted`

Prints one JSON object: success, errors, mark, diff (see diff_models.py; null on the first
run). Only a missing script or a failed mark is a failure (exit 1): a diff that cannot be
made is reported in `errors` and never blocks the build.
"""

import argparse
import contextlib
import json
import os
import sys
import tempfile
from pathlib import Path

import script_history
from diff_models import diff_models
from export_design_stl import export_design_stl


def _err(kind, message, hint):
    return {"type": kind, "message": message, "hint": hint}


def _publish(diff: dict, preview: Path, stem: str) -> None:
    """Move the diff files into preview/; an identical part publishes nothing."""
    made = {key: diff[key] for key in ("png", "glb")}
    diff["png"] = diff["glb"] = None
    if diff["identical"] or not made["png"]:
        return
    preview.mkdir(parents=True, exist_ok=True)
    for key, tmp in made.items():
        target = preview / f"{stem}_diff.{key}"
        if tmp:
            os.replace(tmp, target)
            diff[key] = target.as_posix()
        else:
            target.unlink(missing_ok=True)  # would show an older change beside the new png


def _compare(script: Path, out: dict) -> None:
    report = export_design_stl(str(script))
    if report["errors"]:
        out["errors"] += report["errors"]
        return
    store = script.parent / "diff_baseline"
    store.mkdir(exist_ok=True)
    baseline = store / f"{script.stem}.stl"
    with tempfile.TemporaryDirectory(dir=store) as tmp:
        new = Path(tmp) / "new.stl"
        report["mesh"].export(new)
        try:
            if baseline.exists():
                # Same bytes: identical for sure, so skip drawing it.
                draw = baseline.read_bytes() != new.read_bytes()
                png, glb = (f"{tmp}/diff.png", f"{tmp}/diff.glb") if draw else (None, None)
                diff = diff_models(str(baseline), str(new), png, glb=glb)
                out["errors"] += diff["errors"]
                _publish(diff, script.parent.parent / "preview", script.stem)
                out["diff"] = diff
        finally:
            os.replace(new, baseline)


def part_diff(script: str | Path, accept: bool = False) -> dict:
    """Compare a part with the version last shown and keep the current one as baseline."""
    out: dict = {"success": False, "errors": [], "mark": None, "diff": None}
    path = Path(script).resolve()
    if not path.is_file():
        out["errors"].append(_err("no_script", f"no script {script}", "Pass build/<part_id>.py"))
        return out
    if accept:
        try:
            out["mark"] = script_history.mark(path, "accepted")
        except OSError as exc:
            out["errors"].append(_err("mark_failed", str(exc), "Check that build/ is writable"))
            return out
    out["success"] = True
    try:
        _compare(path, out)
    except Exception as exc:
        out["errors"].append(
            _err("diff_failed", f"{type(exc).__name__}: {exc}", "The part itself is unaffected")
        )
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("script", help="build/<part_id>.py or build/<part_id>_stub.py")
    ap.add_argument("--accept", action="store_true", help="also mark the script `accepted`")
    args = ap.parse_args(argv)
    # A part script may print; stdout carries only the JSON.
    with contextlib.redirect_stdout(sys.stderr):
        result = part_diff(args.script, args.accept)
    print(json.dumps(result, indent=2))
    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())
