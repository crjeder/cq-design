import gen_symbols


def test_symbols_md_is_current():
    assert gen_symbols.OUT.read_text(encoding="utf-8") == gen_symbols.render(), (
        "SYMBOLS.md is stale: run `uv run python src/gen_symbols.py`"
    )
