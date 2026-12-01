## ADDED Requirements

### Requirement: Optional timing fields on attempt records
An attempt record MAY carry `wall_ms` (int, milliseconds of the `run_cadquery_model.py`
run that produced it) and `cadquery_import_ms` (int, milliseconds of the cold
`import cadquery` in `run_model_shim.py`). `validate_attempt` SHALL accept a record
without either field and SHALL reject a present field whose value is not an int (a bool
is not an int). The wrapper's `--attempts-log` path SHALL write `wall_ms` on every
record it appends and `cadquery_import_ms` whenever the shim reported it. The
run_cadquery_model JSON contract SHALL NOT change.

#### Scenario: Old record stays valid
- **WHEN** a record written before this change, with neither timing field, is validated
- **THEN** `validate_attempt` returns no problems

#### Scenario: Timing fields accepted
- **WHEN** a record carries `wall_ms: 5321` and `cadquery_import_ms: 1840`
- **THEN** `validate_attempt` returns no problems

#### Scenario: Bad timing type rejected
- **WHEN** a record carries `wall_ms: "5s"`
- **THEN** `validate_attempt` reports that `wall_ms` must be int

#### Scenario: Wrapper writes wall time
- **WHEN** `run_cadquery_model.py build/lid.py --attempts-log build/attempts.jsonl` runs
- **THEN** the appended record has an int `wall_ms` and an int `cadquery_import_ms`

### Requirement: Tool-call log
`render_preview.py`, `quality_gate.py` and every `src/*_check.py` CLI except
`install_check.py` SHALL, on each run, append one JSON line
`{tool, part_id, ms, payload_bytes, ts}` to `build/tool_calls.jsonl`, where `tool` is
the script stem, `part_id` is the stem of the first `.py`/`.stl`/`.step` path argument
or null, `ms` is the run's wall time, and `payload_bytes` is the UTF-8 size of what the
CLI wrote to stdout. The `build/` directory SHALL be `./build` when it exists, else the
nearest ancestor named `build` of that path argument; when neither exists, nothing SHALL
be written. The line SHALL be written even when the CLI exits through `SystemExit`.
A failure to write the line SHALL NOT change the CLI's output or exit code.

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

### Requirement: Attempt stats command
`python src/log.py attempt stats <path>... [--top N]` SHALL read every given
`attempts.jsonl`, expanding a directory to every `attempts.jsonl` beneath it, and print
JSON `{"files", "records", "failed", "types"}`. It SHALL read raw records in file order,
not folded ones. `types` SHALL hold one entry per error type `{type, count, parts,
fixed_next}`, where `count` is the number of failed records listing the type (once per
record), `parts` is the number of distinct `(file, part_id)` pairs with such a record,
and `fixed_next` is how many of those records are directly followed, for the same file
and part, by a pass record. Entries SHALL be sorted by `count` descending, then `type`;
`--top N` SHALL keep the first N. Unparseable lines SHALL be skipped.

#### Scenario: Counts over one log
- **WHEN** a log for part `lid` has records fail `[thin_interface]`, fail
  `[thin_interface, silent_boolean]`, pass
- **THEN** `thin_interface` has `count: 2, parts: 1, fixed_next: 1` and
  `silent_boolean` has `count: 1, parts: 1, fixed_next: 1`

#### Scenario: Eval run directory
- **WHEN** the argument is a directory holding `a/build/attempts.jsonl` and
  `b/build/attempts.jsonl`, each with a failed `housing` record of type `occ_exception`
- **THEN** `files` is 2 and `occ_exception` has `parts: 2`

#### Scenario: Top N
- **WHEN** three error types occur and `--top 1` is given
- **THEN** `types` holds only the most frequent one
