"""Detect output-token exhaustion in a `claude -p --output-format json` envelope."""

# (envelope field, value) pairs observed when the run ends on the output-token cap
SIGNALS = (("api_error", "max_output_tokens"),)


def output_token_error(env: dict) -> dict | None:
    """Return {"field", "value"} naming the signalling field, or None."""
    for field, value in SIGNALS:
        if env.get(field) == value:
            return {"field": field, "value": value}
    return None


def describe(name: str, hit: dict) -> str:
    return (
        f"{name}: output token limit reached (envelope {hit['field']}={hit['value']!r}); "
        "any script written in this run may be truncated"
    )
