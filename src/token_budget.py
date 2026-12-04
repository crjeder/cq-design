#!/usr/bin/env python3
"""Token budget for the part loop: estimate, trim builder-prompt sections, report spend.

Usage:
    python token_budget.py report [--attempts build/attempts.jsonl]

Prints per-part and part-loop cumulative rendered-prompt tokens against the optional
`budget` limits in skill_config.json. Figures are estimates (~chars/4), not billed tokens.

estimate_tokens is adapted from CadAgent core/token_budget.py (MIT,
https://github.com/SSSSSia/CadAgent).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping
from pathlib import Path

from log import _read_records, fold_attempts

SKILL_DIR = Path(__file__).resolve().parent.parent
SHED_ORDER = ["FDM_GUIDELINES", "ENGINEERING_RULES", "CQ_REFERENCE"]
FDM_ERRORS = {
    "overhang_exceeded",
    "thin_interface",
    "sliver_fin",
    "vertical_feature_below_layer",
    "bridges_detected",
}
LIMIT_KEYS = ("prompt_tokens", "part_prompt_tokens", "part_loop_tokens")


def _is_cjk(cp: int) -> bool:
    return (
        0x4E00 <= cp <= 0x9FFF
        or 0x3400 <= cp <= 0x4DBF
        or 0xF900 <= cp <= 0xFAFF
        or 0x3000 <= cp <= 0x303F
        or 0xFF00 <= cp <= 0xFFEF
    )


def estimate_tokens(text: str) -> int:
    """~4 chars/token for non-CJK, ~1.5 chars/token for CJK; 0 for empty text."""
    if not text:
        return 0
    cjk = sum(1 for ch in text if _is_cjk(ord(ch)))
    return max(1, int(cjk / 1.5) + int((len(text) - cjk) / 4))


def load_budget() -> dict[str, int | None]:
    """`budget` limits: ./skill_config.json overrides the shipped default; absent = None."""
    limits: dict[str, int | None] = dict.fromkeys(LIMIT_KEYS)
    for path in (SKILL_DIR / "src/skill_config.default.json", Path("skill_config.json")):
        if path.is_file():
            block = json.loads(path.read_text(encoding="utf-8")).get("budget") or {}
            for key in LIMIT_KEYS:
                if key in block:
                    limits[key] = block[key]
    return limits


def shed_for_attempt(attempt: int, errors: set[str], has_load: bool) -> list[str]:
    """Sections a re-attempt after a failure does not need, given the part's recorded errors."""
    if attempt <= 1 or not errors:
        return []
    shed = []
    if not errors & FDM_ERRORS:
        shed.append("FDM_GUIDELINES")
    if not has_load:
        shed.append("ENGINEERING_RULES")
    if not errors - FDM_ERRORS:
        shed.append("CQ_REFERENCE")
    return shed


def spend(records: list[dict]) -> dict[str, dict]:
    """Per part: {attempts: {n: tokens|None}} from prompt_chars (last record per attempt)."""
    parts: dict[str, dict] = {}
    for rec in fold_attempts(records):
        chars = rec.get("prompt_chars")
        parts.setdefault(rec["part_id"], {})[rec["attempt"]] = None if chars is None else chars // 4
    return parts


def effective_cap(
    limits: Mapping[str, int | None], records: list[dict], part_id: str, attempt: int
) -> int | None:
    """Smallest of the prompt cap and the part / part-loop budget left before `attempt`."""
    caps: list[int | None] = [limits["prompt_tokens"]]
    prior = {
        pid: sum(t or 0 for n, t in atts.items() if not (pid == part_id and n >= attempt))
        for pid, atts in spend(records).items()
    }
    if limits["part_prompt_tokens"] is not None:
        caps.append(limits["part_prompt_tokens"] - prior.get(part_id, 0))
    if limits["part_loop_tokens"] is not None:
        caps.append(limits["part_loop_tokens"] - sum(prior.values()))
    known = [c for c in caps if c is not None]
    return max(0, min(known)) if known else None


def fit(render, cap: int | None, shed: list[str]) -> tuple[str, list[str], bool]:
    """Render with `shed` sections dropped, then drop more in SHED_ORDER until it fits `cap`.

    `render(shed_list) -> text`. Returns (text, shed_list, exhausted); exhausted means the
    prompt still exceeds `cap` with every optional section shed.
    """
    shed = list(shed)
    text = render(shed)
    for name in SHED_ORDER:
        if cap is None or estimate_tokens(text) <= cap:
            break
        if name not in shed:
            shed.append(name)
            text = render(shed)
    return text, shed, cap is not None and estimate_tokens(text) > cap


def report(records: list[dict], limits: Mapping[str, int | None]) -> dict:
    parts = {}
    unknown = []
    for pid, atts in spend(records).items():
        known = [t for t in atts.values() if t is not None]
        unknown += [{"part_id": pid, "attempt": n} for n, t in atts.items() if t is None]
        total = sum(known)
        cap = limits["part_prompt_tokens"]
        parts[pid] = {
            "attempts": len(atts),
            "tokens": total,
            "over": cap is not None and total > cap,
        }
    loop_total = sum(p["tokens"] for p in parts.values())
    cap = limits["part_loop_tokens"]
    return {
        "parts": parts,
        "part_loop": {"tokens": loop_total, "over": cap is not None and loop_total > cap},
        "limits": limits,
        "unknown_attempts": unknown,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("report")
    p.add_argument("--attempts", type=Path, default=Path("build/attempts.jsonl"))
    args = parser.parse_args(argv)
    print(json.dumps(report(_read_records(args.attempts), load_budget())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
