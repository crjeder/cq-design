import json

import pytest
from test_render_prompt import _plan

import render_prompt as rp
import token_budget as tb

NO_LIMITS: dict[str, int | None] = dict.fromkeys(tb.LIMIT_KEYS)


def test_estimate_tokens():
    assert tb.estimate_tokens("a" * 400) == 100
    assert tb.estimate_tokens("中" * 30) == 20
    assert tb.estimate_tokens("") == 0
    assert tb.estimate_tokens("a") == 1


def test_load_budget_local_overrides_default(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert tb.load_budget()["part_prompt_tokens"] is None
    (tmp_path / "skill_config.json").write_text(json.dumps({"budget": {"prompt_tokens": 7}}))
    assert tb.load_budget()["prompt_tokens"] == 7


def test_shed_for_attempt():
    assert tb.shed_for_attempt(1, {"overhang_exceeded"}, False) == []
    assert tb.shed_for_attempt(2, set(), False) == []
    assert tb.shed_for_attempt(2, {"overhang_exceeded"}, False) == [
        "ENGINEERING_RULES",
        "CQ_REFERENCE",
    ]
    assert tb.shed_for_attempt(2, {"mystery"}, True) == ["FDM_GUIDELINES"]


def test_fit_sheds_in_order_and_flags_exhaustion():
    parts = {"FDM_GUIDELINES": "a" * 400, "ENGINEERING_RULES": "b" * 400, "CQ_REFERENCE": "c" * 400}

    def render(shed):
        return "".join("" if k in shed else v for k, v in parts.items()) + "x" * 40

    assert tb.fit(render, None, [])[1] == []
    _, shed, exhausted = tb.fit(render, 250, [])
    assert shed == ["FDM_GUIDELINES"] and not exhausted
    _, shed, exhausted = tb.fit(render, 5, [])
    assert shed == tb.SHED_ORDER and exhausted


def _attempts(*recs):
    return [
        {"part_id": p, "attempt": n, "prompt_chars": c, "error_types": e} for p, n, c, e in recs
    ]


def test_effective_cap_uses_remaining_part_and_loop_budget():
    recs = _attempts(("lid", 1, 72000, []), ("base", 1, 8000, []))
    limits = {"prompt_tokens": 9999, "part_prompt_tokens": 20000, "part_loop_tokens": 100000}
    assert tb.effective_cap(limits, recs, "lid", 2) == 2000
    assert tb.effective_cap({**limits, "part_prompt_tokens": None}, recs, "lid", 2) == 9999
    assert tb.effective_cap(NO_LIMITS, recs, "lid", 2) is None
    # the current attempt's own earlier render does not count against itself
    assert tb.effective_cap(limits, recs, "lid", 1) == 9999


def test_report_flags_over_and_unknown_attempts():
    recs = _attempts(("lid", 1, 40000, []), ("lid", 2, None, []), ("base", 1, 400, []))
    limits = {**NO_LIMITS, "part_prompt_tokens": 5000}
    out = tb.report(recs, limits)
    assert out["parts"]["lid"] == {"attempts": 2, "tokens": 10000, "over": True}
    assert out["parts"]["base"]["over"] is False
    assert out["unknown_attempts"] == [{"part_id": "lid", "attempt": 2}]
    assert out["part_loop"] == {"tokens": 10100, "over": False}


def _render(monkeypatch, limits, plan, part, attempts=None):
    monkeypatch.setattr(rp, "load_budget", lambda: limits)
    info: dict = {}
    text, _ = rp.render_builder(plan, part, None, attempts, info)
    return text, info


def test_render_builder_no_limits_trims_nothing(monkeypatch):
    plan, part = _plan()
    text, info = _render(monkeypatch, NO_LIMITS, plan, part)
    assert info["trimmed"] == [] and not info["budget_exhausted"]
    assert info["tokens"] == tb.estimate_tokens(text)
    assert "omitted to save tokens" not in text


def test_render_builder_over_cap_sheds_with_pointer(monkeypatch):
    plan, part = _plan()
    full, info = _render(monkeypatch, NO_LIMITS, plan, part)
    cap = info["tokens"] - 1
    text, info = _render(monkeypatch, {**NO_LIMITS, "prompt_tokens": cap}, plan, part)
    assert info["trimmed"][0] == "FDM_GUIDELINES"
    assert "omitted to save tokens" in text
    text, info = _render(monkeypatch, {**NO_LIMITS, "prompt_tokens": 1}, plan, part)
    assert info["trimmed"] == tb.SHED_ORDER and info["budget_exhausted"]


@pytest.mark.parametrize(
    ("errors", "kept"),
    [(["overhang_exceeded"], "FDM_GUIDELINES"), ([], None)],
)
def test_render_builder_reattempt_injects_by_error(monkeypatch, tmp_path, errors, kept):
    plan, part = _plan()
    log_entries: list[dict] = [{"ts": "t", "kind": "initial", "text": "a lid"}]
    plan["request_log"] = log_entries
    log_entries.append({"ts": "t", "kind": "correction", "text": "fix", "targets": ["lid"]})
    log = tmp_path / "attempts.jsonl"
    log.write_text(
        json.dumps({"part_id": "lid", "attempt": 1, "error_types": errors, "prompt_chars": 4})
    )
    _, info = _render(monkeypatch, NO_LIMITS, plan, part, log)
    if kept:
        assert info["trimmed"] == ["ENGINEERING_RULES", "CQ_REFERENCE"]
    else:
        assert info["trimmed"] == []
