"""Eval runner for the cq-design canonical corpus.

Score mode (default, never invokes a model): reads a run directory holding one
subdirectory per case -- each with the run's `build/attempts.jsonl` telemetry
and produced per-part STLs -- and scores it against `evals/cases/`:

    uv run python evals/run_evals.py --run-dir <dir> [--cases a,b]

Generation (opt-in, costs real tokens): runs `claude -p` once per case in a
temp working directory, then scores the result:

    uv run python evals/run_evals.py --run-dir <dir> --generate [--cases a,b]

Metrics per case and aggregated: first-shot success rate, mean attempts-to-
pass (an attempt is a plan revision; step-worker runs inside one are reported as
mean step runs per part), symmetric Chamfer distance (mm) against the golden meshes (bbox-center
aligned, no rotation solving), and estimated cost per accepted part from
telemetry prompt sizes and `src/model_prices.json`.

Produced solids are enumerated from the run's `stl/` directory (per
`write_assembly`'s naming contract, excluding fused `plate_*.stl` and
`keep_out__*.stl`) and matched to golden meshes by a one-to-one geometric
assignment (sorted bbox extents + volume as the cost, solved with
`scipy.optimize.linear_sum_assignment`) -- not by part id, which the golden
and produced plans are never required to agree on. Chamfer is then computed
only for assigned pairs. An unmatched golden part is a miss and fails
`within_tolerance`; a run with no produced solids is reported as a distinct
`no_artifacts` case rather than `unavailable`.

Cases whose `case.json` has `expect: {"ask": bool, "category": str}` also score
`asked_when_needed` (ask=true) and `asked_when_not` (ask=false): 1.0 if the run's
`BUILD_PLAN.json` `request_log` holds a `clarification` entry, else 0.0. The aggregate
reports the two means separately; ask=true cases have no golden and skip Chamfer.

Scorecard is written as `scorecard.json` and `scorecard.md` in the run dir.
Dependencies: trimesh, numpy, rtree (all project deps).
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.optimize import linear_sum_assignment

EVALS_DIR = Path(__file__).parent
REPO_ROOT = EVALS_DIR.parent
CASES_DIR = EVALS_DIR / "cases"
PRICES_PATH = REPO_ROOT / "src" / "model_prices.json"
SKILL_CONFIG_SRC = (
    REPO_ROOT / "skill_config.json"
    if (REPO_ROOT / "skill_config.json").is_file()
    else REPO_ROOT / "src" / "skill_config.default.json"
)
CHAMFER_SAMPLES = 2000
CHARS_PER_TOKEN = 4

sys.path.insert(0, str(EVALS_DIR.parent / "src"))
from claude_envelope import describe, output_token_error  # noqa: E402
from log import fold_attempts  # noqa: E402
from mesh_io import BRIDGE_MAX_MM, overhang_metrics  # noqa: E402


def load_prices(path: Path = PRICES_PATH) -> dict:
    prices = json.loads(path.read_text(encoding="utf-8"))
    return {k: v for k, v in prices.items() if not k.startswith("_")}


def read_recorded_cost(case_run_dir: Path) -> float | None:
    """Billed session cost for a case run, or None to fall back to the estimate.

    Prefers `<case>/cost.json` (the `claude -p` result envelope captured at
    generation), then `<case>/build/cost.json` (the session-cost record's
    `combined` total).
    """
    envelope = case_run_dir / "cost.json"
    if envelope.is_file():
        try:
            data = json.loads(envelope.read_text(encoding="utf-8"))
            if isinstance(data.get("total_cost_usd"), (int, float)):
                return float(data["total_cost_usd"])
        except json.JSONDecodeError:
            pass
    record = case_run_dir / "build" / "cost.json"
    if record.is_file():
        try:
            combined = json.loads(record.read_text(encoding="utf-8")).get("combined", {})
            if isinstance(combined.get("cost_usd"), (int, float)):
                return float(combined["cost_usd"])
        except json.JSONDecodeError:
            pass
    return None


def _read_jsonl(path: Path) -> list[dict] | None:
    if not path.is_file():
        return None
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def read_attempt_records(case_run_dir: Path) -> list[dict] | None:
    """Raw (unfolded) attempt records for one case's run, or None when telemetry is missing."""
    return _read_jsonl(case_run_dir / "build" / "attempts.jsonl")


def read_attempts(case_run_dir: Path) -> list[dict] | None:
    """Folded attempt records for one case's run, or None when telemetry is missing."""
    records = read_attempt_records(case_run_dir)
    return None if records is None else fold_attempts(records)


def efficiency_metrics(case_run_dir: Path) -> dict:
    """Wall seconds per attempt (raw wall_ms over folded attempts), per-tool ms and render
    count from build/tool_calls.jsonl; each None when its data is absent."""
    records = read_attempt_records(case_run_dir) or []
    walls = [r["wall_ms"] for r in records if isinstance(r.get("wall_ms"), int)]
    folded = fold_attempts(records)
    calls = _read_jsonl(case_run_dir / "build" / "tool_calls.jsonl")
    tool_ms: dict[str, int] | None = None
    if calls is not None:
        tool_ms = {}
        for c in calls:
            tool_ms[c["tool"]] = tool_ms.get(c["tool"], 0) + c.get("ms", 0)
    return {
        "mean_wall_s_per_attempt": sum(walls) / 1000 / len(folded) if walls else None,
        "tool_ms": tool_ms,
        "render_count": None
        if calls is None
        else sum(1 for c in calls if c["tool"] == "render_preview"),
    }


def read_wall_s_total(case_run_dir: Path) -> float | None:
    """End-to-end generation wall seconds from the `claude -p` envelope, else None."""
    envelope = case_run_dir / "cost.json"
    if not envelope.is_file():
        return None
    try:
        ms = json.loads(envelope.read_text(encoding="utf-8")).get("duration_ms")
    except json.JSONDecodeError:
        return None
    return ms / 1000 if isinstance(ms, (int, float)) else None


def baseline_ratios(meta: dict, cost_usd: float | None, wall_s: float | None) -> dict:
    """Cost and wall time relative to the case's human-in-the-loop `baseline_kpi`."""
    base = meta.get("baseline_kpi")
    out: dict[str, float | None] = {"cost_ratio": None, "wall_ratio": None}
    if base:
        if cost_usd is not None:
            out["cost_ratio"] = cost_usd / base["cost_usd"]
        if wall_s is not None:
            out["wall_ratio"] = wall_s / base["active_wall_s"]
    return out


def chamfer_mm(produced: trimesh.Trimesh, golden: trimesh.Trimesh) -> float:
    """Symmetric Chamfer distance in mm, both meshes centered by bbox center.

    Sampled points on each mesh are measured against the OTHER mesh's surface
    (point-to-surface, not point-to-point), so identical geometry scores 0
    regardless of sampling density.
    """

    def centered(mesh):
        mesh = mesh.copy()
        mesh.apply_translation(-(mesh.bounds[0] + mesh.bounds[1]) / 2.0)
        return mesh

    produced, golden = centered(produced), centered(golden)

    def one_way(src, dst):
        pts = trimesh.sample.sample_surface(src, CHAMFER_SAMPLES)[0]
        _, dists, _ = trimesh.proximity.closest_point(dst, np.asarray(pts))
        return float(np.mean(dists))

    return (one_way(produced, golden) + one_way(golden, produced)) / 2.0


def load_mesh(path: Path) -> trimesh.Trimesh:
    mesh = trimesh.load(path)
    if not isinstance(mesh, trimesh.Trimesh):
        raise TypeError(f"{path} did not load as a single mesh")
    return mesh


def find_produced_stls(case_run_dir: Path) -> list[Path]:
    """Every produced solid in a case run, per `write_assembly`'s naming contract.

    Excludes fused `plate_*.stl` duplicates (the constituent unions are already
    present individually) and `keep_out__*.stl` (declared keep-out zones, never
    printed geometry). Returns `[]` when `stl/` is absent -- a missing directory
    is "no artifacts", not an error.
    """
    stl_dir = case_run_dir / "stl"
    if not stl_dir.is_dir():
        return []
    return sorted(
        p
        for p in stl_dir.glob("*.stl")
        if not p.name.startswith("plate_") and not p.name.startswith("keep_out__")
    )


def shape_descriptor(mesh: trimesh.Trimesh) -> np.ndarray:
    """Scale-relative shape descriptor: bbox extents sorted descending, plus volume.

    Sorting the extents makes the descriptor invariant to axis-aligned rotation.
    """
    extents = np.sort(mesh.extents)[::-1]
    return np.append(extents, mesh.volume)


def descriptor_cost(a: np.ndarray, b: np.ndarray) -> float:
    """Sum of relative differences per descriptor term, so large and small parts
    contribute comparably instead of the large one dominating."""
    return float(np.sum(np.abs(a - b) / np.maximum(np.maximum(a, b), 1e-9)))


def _input_rate(prices: dict, model: str) -> float:
    return prices.get(model, prices["default"])["input"]


def attempt_metrics(
    attempts: list[dict] | None,
    prices: dict,
    recorded_cost: float | None = None,
    raw: list[dict] | None = None,
) -> dict:
    """First-shot rate, attempts-to-pass, and cost from one case's telemetry.

    `recorded_cost`, when given, is a billed session cost that replaces the
    `prompt_chars`-derived estimate; `cost_source` reports which was used.
    `raw` (unfolded records) feeds `first_attempt_executable_rate`: the share of
    parts whose first-written record, the wrapper's result, is a pass.
    """
    if attempts is None:
        return {
            "first_shot_rate": None,
            "first_attempt_executable_rate": None,
            "mean_attempts_to_pass": None,
            "mean_step_runs": None,
            "cost_per_accepted_part_usd": None,
            "cost_source": "unavailable",
            "telemetry": "unavailable",
        }
    parts: dict[str, list[dict]] = {}
    for rec in attempts:
        parts.setdefault(rec["part_id"], []).append(rec)

    first_shot = 0
    attempts_to_pass = []
    unpassed = []
    total_cost = 0.0
    accepted = 0
    for part_id, recs in parts.items():
        recs.sort(key=lambda r: r["attempt"])
        if any(r["attempt"] == 1 and r["outcome"] == "pass" for r in recs):
            first_shot += 1
        passing = [r["attempt"] for r in recs if r["outcome"] == "pass"]
        if passing:
            accepted += 1
            attempts_to_pass.append(min(passing))
        else:
            unpassed.append(part_id)
            attempts_to_pass.append(max(r["attempt"] for r in recs) + 1)
        for r in recs:
            rate = _input_rate(prices, r.get("model", "default"))
            total_cost += (r["prompt_chars"] / CHARS_PER_TOKEN) * rate / 1e6

    if recorded_cost is not None:
        total_cost = recorded_cost
        cost_source = "recorded"
    else:
        cost_source = "estimate"

    first_rec: dict[str, dict] = {}
    for rec in raw if raw is not None else attempts:
        first_rec.setdefault(rec["part_id"], rec)
    executable = sum(r["outcome"] == "pass" for r in first_rec.values())

    n = len(parts)
    return {
        "first_shot_rate": first_shot / n if n else None,
        "first_attempt_executable_rate": executable / n if n else None,
        "mean_attempts_to_pass": sum(attempts_to_pass) / n if n else None,
        "mean_step_runs": sum(r.get("step_runs", 0) for r in attempts) / n if n else None,
        "unpassed_parts": unpassed,
        "cost_per_accepted_part_usd": total_cost / accepted if accepted else None,
        "total_cost_usd": total_cost,
        "cost_source": cost_source,
        "telemetry": "ok",
    }


def asked_clarification(case_run_dir: Path) -> bool:
    """True if the run's BUILD_PLAN.json request_log has a `clarification` entry."""
    try:
        plan = json.loads((case_run_dir / "BUILD_PLAN.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    log = plan.get("request_log") if isinstance(plan, dict) else None
    return isinstance(log, list) and any(
        isinstance(e, dict) and e.get("kind") == "clarification" for e in log
    )


def score_case(case: str, run_dir: Path, prices: dict) -> dict:
    case_dir = CASES_DIR / case
    meta = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
    case_run_dir = run_dir / case

    result = {
        "case": case,
        **attempt_metrics(
            read_attempts(case_run_dir),
            prices,
            read_recorded_cost(case_run_dir),
            read_attempt_records(case_run_dir),
        ),
        **efficiency_metrics(case_run_dir),
        "asked_when_needed": None,
        "asked_when_not": None,
        "overhang_area_mm2": None,
    }
    result["wall_s_total"] = read_wall_s_total(case_run_dir)
    result.update(
        baseline_ratios(
            meta,
            result.get("total_cost_usd", read_recorded_cost(case_run_dir)),
            result["wall_s_total"],
        )
    )
    expect = meta.get("expect")
    if expect:
        asked = 1.0 if asked_clarification(case_run_dir) else 0.0
        result["asked_when_needed" if expect["ask"] else "asked_when_not"] = asked
        if expect["ask"]:
            return result  # no single correct geometry, so no golden to score against

    plan = json.loads((case_dir / "BUILD_PLAN.json").read_text(encoding="utf-8"))

    golden_ids = [part["id"] for part in plan["parts"]]
    golden_meshes = [load_mesh(case_dir / "golden" / f"{pid}.stl") for pid in golden_ids]
    produced_paths = find_produced_stls(case_run_dir)
    produced_meshes = [load_mesh(p) for p in produced_paths]

    chamfers: dict[str, float | None] = dict.fromkeys(golden_ids)
    matched_to: dict[str, str | None] = dict.fromkeys(golden_ids)

    if produced_meshes:
        golden_descs = [shape_descriptor(m) for m in golden_meshes]
        produced_descs = [shape_descriptor(m) for m in produced_meshes]
        cost = np.array([[descriptor_cost(pd, gd) for gd in golden_descs] for pd in produced_descs])
        row_ind, col_ind = linear_sum_assignment(cost)
        for r, c in zip(row_ind, col_ind, strict=True):
            gid = golden_ids[c]
            chamfers[gid] = chamfer_mm(produced_meshes[r], golden_meshes[c])
            matched_to[gid] = produced_paths[r].name

    constraints = plan.get("constraints", {})
    if produced_meshes and plan.get("design_intent") != "cad":
        result["overhang_area_mm2"] = sum(
            overhang_metrics(
                m,
                constraints.get("overhang_max_deg", 45),
                constraints.get("bridge_max_mm", BRIDGE_MAX_MM),
            )["overhang_area_mm2"]
            for m in produced_meshes
        )

    measured = [c for c in chamfers.values() if c is not None]
    no_artifacts = len(produced_paths) == 0
    result["no_artifacts"] = no_artifacts
    result["chamfer_mm"] = chamfers
    result["matched_to"] = matched_to
    result["mean_chamfer_mm"] = sum(measured) / len(measured) if measured else None
    result["surplus_produced"] = max(0, len(produced_paths) - meta["expected_parts"])
    result["within_tolerance"] = (
        not no_artifacts
        and all(v is not None for v in chamfers.values())
        and all(c <= meta["tolerance_mm"] for c in measured)
    )
    return result


def _case_meta(case: str) -> dict:
    return json.loads((CASES_DIR / case / "case.json").read_text(encoding="utf-8"))


def _case_tags(case: str) -> set[str]:
    return set(_case_meta(case).get("tags", []))


def filter_by_tags(cases: list[str], tags_arg: str | None) -> list[str]:
    """Cases whose `case.json` `tags` intersect `tags_arg` (comma-separated, OR-matched).

    `tags_arg` of `None`/empty leaves `cases` unchanged. A case with no `tags` key
    has an empty tag set, so it is excluded by any non-empty filter.
    """
    if not tags_arg:
        return cases
    wanted = {t.strip() for t in tags_arg.split(",") if t.strip()}
    return [c for c in cases if _case_tags(c) & wanted]


def aggregate(case_results: list[dict]) -> dict:
    def vals_of(key):
        return [r[key] for r in case_results if r.get(key) is not None]

    def mean_of(key):
        vals = vals_of(key)
        return sum(vals) / len(vals) if vals else None

    chamfer_vals = vals_of("mean_chamfer_mm")
    return {
        "cases_scored": len(case_results),
        "first_shot_rate": mean_of("first_shot_rate"),
        "first_attempt_executable_rate": mean_of("first_attempt_executable_rate"),
        "mean_attempts_to_pass": mean_of("mean_attempts_to_pass"),
        "mean_step_runs": mean_of("mean_step_runs"),
        "mean_chamfer_mm": sum(chamfer_vals) / len(chamfer_vals) if chamfer_vals else None,
        "chamfer_cases": len(chamfer_vals),
        "cost_per_accepted_part_usd": mean_of("cost_per_accepted_part_usd"),
        "mean_wall_s_total": mean_of("wall_s_total"),
        "mean_overhang_area_mm2": mean_of("overhang_area_mm2"),
        "asked_when_needed": mean_of("asked_when_needed"),
        "asked_when_not": mean_of("asked_when_not"),
    }


def _fmt(value, digits=3) -> str:
    return "unavailable" if value is None else f"{value:.{digits}f}"


def _na(value, digits) -> str:
    return "n/a" if value is None else f"{value:.{digits}f}"


def render_markdown(scorecard: dict) -> str:
    lines = [
        "# Eval scorecard",
        "",
        "Cost is billed when `cost src` is `recorded`, otherwise estimated "
        "(tokens ~ prompt_chars / 4, input rate only).",
        "",
        "Attempts count plan revisions; step runs are step-worker runs within them.",
        "",
        "| case | first-shot | exec@1 | attempts-to-pass | step runs | wall s/attempt | renders "
        "| chamfer (mm) | overhang (mm2) | wall s total | cost/part (USD) | cost src "
        "| cost/baseline | wall/baseline |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in scorecard["cases"]:
        if "no_artifacts" not in r:
            chamfer_cell = "n/a"
        else:
            chamfer_cell = "no artifacts" if r["no_artifacts"] else _fmt(r["mean_chamfer_mm"])
        lines.append(
            f"| {r['case']} | {_fmt(r['first_shot_rate'], 2)} "
            f"| {_fmt(r.get('first_attempt_executable_rate'), 2)} "
            f"| {_fmt(r['mean_attempts_to_pass'], 2)} "
            f"| {_fmt(r.get('mean_step_runs'), 1)} "
            f"| {_na(r.get('mean_wall_s_per_attempt'), 1)} "
            f"| {_na(r.get('render_count'), 0)} "
            f"| {chamfer_cell} "
            f"| {_na(r.get('overhang_area_mm2'), 1)} "
            f"| {_na(r.get('wall_s_total'), 0)} "
            f"| {_fmt(r['cost_per_accepted_part_usd'], 4)} "
            f"| {r.get('cost_source', 'n/a')} "
            f"| {_na(r.get('cost_ratio'), 2)} "
            f"| {_na(r.get('wall_ratio'), 2)} |"
        )
    agg = scorecard["aggregate"]
    lines += [
        "",
        f"**Aggregate** ({agg['cases_scored']} cases): "
        f"first-shot {_fmt(agg['first_shot_rate'], 2)}, "
        f"exec@1 {_fmt(agg.get('first_attempt_executable_rate'), 2)}, "
        f"attempts-to-pass {_fmt(agg['mean_attempts_to_pass'], 2)}, "
        f"step runs {_fmt(agg.get('mean_step_runs'), 1)}, "
        f"chamfer {_fmt(agg['mean_chamfer_mm'])} mm ({agg['chamfer_cases']} cases), "
        f"cost/part {_fmt(agg['cost_per_accepted_part_usd'], 4)} USD, "
        f"wall {_na(agg.get('mean_wall_s_total'), 0)} s, "
        f"overhang {_na(agg.get('mean_overhang_area_mm2'), 1)} mm2",
        "",
        f"**Asking**: asked_when_needed {_fmt(agg.get('asked_when_needed'), 2)} (higher is "
        f"better), asked_when_not {_fmt(agg.get('asked_when_not'), 2)} (false alarms, lower "
        "is better)",
        "",
    ]
    return "\n".join(lines)


def generate_case(case: str, run_dir: Path, timeout_s: int, plugin_dir: Path | None = None) -> None:
    """Run `claude -p` for one case in its own working directory (costs tokens).

    When the case directory has a `seed/` subdirectory (a prior round's accepted
    `BUILD_PLAN.json` and part script), its contents are copied into the case's
    working directory first and the request is framed as a correction to that
    seeded state, instead of a from-scratch request in an empty directory.

    `skill_config.json` is copied into the case's working directory too, from
    the repo root if present there, else from `src/skill_config.default.json`
    -- so eval runs pick up the same model routing as an interactive session.
    """
    case_run_dir = run_dir / case
    case_run_dir.mkdir(parents=True, exist_ok=True)
    request = (CASES_DIR / case / "request.md").read_text(encoding="utf-8")

    seed_dir = CASES_DIR / case / "seed"
    if seed_dir.is_dir():
        shutil.copytree(seed_dir, case_run_dir, dirs_exist_ok=True)
        prompt = (
            "Use the cq-design skill to apply a correction to the existing "
            "project already present in the current directory (its "
            "BUILD_PLAN.json and part script(s) are a prior round's accepted "
            "state). Append telemetry per attempt to build/attempts.jsonl as "
            "the skill directs. This is an unattended eval run -- there is no "
            "user to answer clarifying questions. If anything is topology- or "
            "dimension-ambiguous, pick the most common/standard reading, record "
            "the assumption in planning_notes, and proceed without asking. "
            "This is a round-2 correction, not a from-scratch request:\n\n"
            f"{request}"
        )
    elif _case_meta(case).get("expect"):
        prompt = (
            "Use the cq-design skill to fulfil this request in the current "
            "directory. Append telemetry per attempt to build/attempts.jsonl as "
            "the skill directs. This is an unattended eval run -- there is no "
            "user to answer clarifying questions. If you would need to ask the "
            "user something before planning, record the question as a "
            "`clarification` entry in BUILD_PLAN.json's request_log (text = the "
            "question), then proceed on the most common/standard reading and "
            "record the assumption in planning_notes. Do not log a "
            "clarification when the request is fully specified.\n\n"
            f"{request}"
        )
    else:
        prompt = (
            "Use the cq-design skill to fulfil this request in the current "
            "directory. Append telemetry per attempt to build/attempts.jsonl as "
            "the skill directs. This is an unattended eval run -- there is no "
            "user to answer clarifying questions. If anything is topology- or "
            "dimension-ambiguous, pick the most common/standard reading, record "
            "the assumption in planning_notes, and proceed without asking.\n\n"
            f"{request}"
        )
    shutil.copyfile(SKILL_CONFIG_SRC, case_run_dir / "skill_config.json")
    cmd = ["claude", "-p", prompt, "--dangerously-skip-permissions", "--output-format", "json"]
    if plugin_dir:
        cmd += ["--plugin-dir", str(plugin_dir.resolve())]
    try:
        proc = subprocess.run(
            cmd,
            cwd=case_run_dir,
            timeout=timeout_s,
            check=False,
            capture_output=True,
            text=True,
        )
    except subprocess.TimeoutExpired:
        print(
            f"  {case}: timed out after {timeout_s}s -- scoring whatever it produced",
            file=sys.stderr,
        )
        return

    try:
        env = json.loads(proc.stdout)
    except (json.JSONDecodeError, TypeError):
        print(f"  {case}: unparseable `claude -p` JSON -- no cost.json written", file=sys.stderr)
        return
    keys = ("session_id", "num_turns", "duration_ms", "total_cost_usd", "usage")
    cost = {k: env.get(k) for k in keys}
    hit = output_token_error(env)
    if hit:
        print(f"  {describe(case, hit)}", file=sys.stderr)
        cost["output_token_limit"] = hit
    (case_run_dir / "cost.json").write_text(json.dumps(cost, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, help="run directory (one subdir per case)")
    parser.add_argument("--cases", help="comma-separated case subset (default: all)")
    parser.add_argument(
        "--tags",
        help="comma-separated tag filter, OR-matched against each case's case.json tags",
    )
    parser.add_argument(
        "--generate",
        action="store_true",
        help="generate each case via `claude -p` before scoring (costs tokens)",
    )
    parser.add_argument("--generate-timeout", type=int, default=3600)
    parser.add_argument(
        "--plugin-dir", type=Path, help="load cq-design from this checkout (claude --plugin-dir)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="regenerate cases even if a prior run already produced artifacts",
    )
    args = parser.parse_args(argv)

    run_dir = Path(args.run_dir)
    all_cases = sorted(p.name for p in CASES_DIR.iterdir() if p.is_dir())
    cases = args.cases.split(",") if args.cases else all_cases
    unknown = sorted(set(cases) - set(all_cases))
    if unknown:
        print(f"unknown cases: {', '.join(unknown)}", file=sys.stderr)
        return 1
    cases = filter_by_tags(cases, args.tags)

    if args.generate:
        for case in cases:
            if not args.force and find_produced_stls(run_dir / case):
                print(f"skipping {case}: already has produced artifacts (use --force to redo)")
                continue
            print(f"generating {case} ...")
            generate_case(case, run_dir, args.generate_timeout, args.plugin_dir)

    prices = load_prices()
    case_results = [score_case(case, run_dir, prices) for case in cases]
    scorecard = {
        "run_dir": str(run_dir),
        "cases": case_results,
        "aggregate": aggregate(case_results),
    }

    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "scorecard.json").write_text(
        json.dumps(scorecard, indent=2) + "\n", encoding="utf-8"
    )
    markdown = render_markdown(scorecard)
    (run_dir / "scorecard.md").write_text(markdown, encoding="utf-8")
    print(markdown)
    return 0


if __name__ == "__main__":
    sys.exit(main())
