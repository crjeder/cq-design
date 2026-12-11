import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "evals"))

from claude_envelope import describe, output_token_error

FIX = Path(__file__).parent / "fixtures" / "claude_envelope_max_output_tokens.json"


def test_detects_real_envelope():
    env = json.loads(FIX.read_text(encoding="utf-8"))
    hit = output_token_error(env)
    assert hit is not None
    assert hit == {"field": "api_error", "value": "max_output_tokens"}
    assert "api_error='max_output_tokens'" in describe("101", hit)


def test_ignores_other_envelopes():
    assert output_token_error({"is_error": True, "result": "You've hit your session limit"}) is None
    assert output_token_error({"is_error": False, "api_error": None}) is None
    assert output_token_error({}) is None


def test_cadgenbench_run_fixture_records_and_reports(tmp_path, monkeypatch, capsys):
    import cadgenbench_run  # type: ignore[import-not-found]  # pyright: ignore[reportMissingImports]

    env = json.loads(FIX.read_text(encoding="utf-8"))
    fixture = tmp_path / "fx"
    fixture.mkdir()
    (fixture / "description.yaml").write_text("x: 1")
    monkeypatch.setattr(
        cadgenbench_run.subprocess,
        "run",
        lambda cmd, **k: subprocess.CompletedProcess(cmd, 1, json.dumps(env), ""),
    )
    work = tmp_path / "work"
    assert cadgenbench_run.run_fixture(fixture, work, 1) is False
    assert "output token limit reached" in capsys.readouterr().err
    cost = json.loads((work / "cost.json").read_text(encoding="utf-8"))
    assert cost["output_token_limit"]["value"] == "max_output_tokens"


def test_run_evals_generate_case_records_and_reports(tmp_path, monkeypatch, capsys):
    import run_evals  # type: ignore[import-not-found]  # pyright: ignore[reportMissingImports]

    env = json.loads(FIX.read_text(encoding="utf-8"))
    monkeypatch.setattr(
        run_evals.subprocess,
        "run",
        lambda cmd, **k: subprocess.CompletedProcess(cmd, 1, json.dumps(env), ""),
    )
    run_evals.generate_case("wall-hook", tmp_path, 1)
    assert "output token limit reached" in capsys.readouterr().err
    cost = json.loads((tmp_path / "wall-hook" / "cost.json").read_text(encoding="utf-8"))
    assert cost["output_token_limit"]["field"] == "api_error"
