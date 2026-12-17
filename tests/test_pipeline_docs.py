"""Docs must agree with the pipeline state machine (src/milestones.py MILESTONES is the source)."""

import re
from pathlib import Path

import milestones

ROOT = Path(__file__).resolve().parent.parent
# Journal markers written outside the milestone table (see skill/resume.md).
NON_MILESTONE_MARKERS = {"phase0/restart"}


def _doc_text() -> str:
    files = [ROOT / "SKILL.md", *sorted((ROOT / "skill").glob("*.md"))]
    return "\n".join(f.read_text(encoding="utf-8") for f in files)


def test_every_milestone_is_documented_in_the_phase_docs():
    text = _doc_text()
    missing = [m for m in milestones.MILESTONES if m not in text]
    assert not missing, f"milestones missing from SKILL.md / skill/*.md: {missing}"


def test_phase_docs_name_only_known_milestones():
    known = set(milestones.MILESTONES) | NON_MILESTONE_MARKERS
    named = set(re.findall(r"\bphase[0-4]/[a-z_]+", _doc_text()))
    assert named <= known, f"unknown milestones in phase docs: {sorted(named - known)}"
