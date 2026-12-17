## MODIFIED Requirements

### Requirement: Tool-call log
`render_preview.py`, `quality_gate.py` and every remaining `src/*_check.py` CLI except
`install_check.py` SHALL, on each run, append one JSON line
`{tool, part_id, ms, payload_bytes, ts}` to `build/tool_calls.jsonl`, where `tool` is
the script stem, `part_id` is the stem of the first `.py`/`.stl`/`.step` path argument
or null, `ms` is the run's wall time, and `payload_bytes` is the UTF-8 size of what the
CLI wrote to stdout. The `build/` directory SHALL be `./build` when it exists, else the
nearest ancestor named `build` of that path argument; when neither exists, nothing SHALL
be written. The line SHALL be written even when the CLI exits through `SystemExit`.
A failure to write the line SHALL NOT change the CLI's output or exit code.
Modules that have no CLI (their functions are called in-process by `quality_gate.py`)
SHALL NOT write tool-call lines of their own.

#### Scenario: Preview call is logged
- **WHEN** `render_preview.py build/lid.py` runs from the project root
- **THEN** `build/tool_calls.jsonl` gains a line with `tool: "render_preview"`,
  `part_id: "lid"`, and int `ms` and `payload_bytes`

#### Scenario: No build dir, no log
- **WHEN** a check CLI runs in a directory with no `build/` and its path argument has no
  `build` ancestor
- **THEN** no `tool_calls.jsonl` is created and the CLI's output is unchanged

#### Scenario: Failing CLI still logged
- **WHEN** a check CLI exits with code 1 via `sys.exit(1)`
- **THEN** its line is appended and the exit code is still 1

#### Scenario: In-process check is not logged separately
- **WHEN** `quality_gate.py` runs the edge-treatment stage by calling its function
- **THEN** no line with `tool: "edge_treatment_check"` is appended
