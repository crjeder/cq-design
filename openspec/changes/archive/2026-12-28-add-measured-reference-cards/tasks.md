# Tasks

## 1. Gate findings

- [x] 1.1 Add `parameter_assumed` and `parameter_source_missing` to the traceability stage in `src/quality_gate.py`; verify tests for each spec scenario, including a bare tag with a mutability suffix, and that `passed` is unchanged
- [x] 1.2 Document both findings in `reference/scripts.md`; verify the names match the code

## 2. Phase 1 flow

- [x] 2.1 In `skill/phase1_requirements.md`: write `parameters.py` before the exit checkpoint, show the table from its rows, apply corrections to the file, state the `# <origin>: <how>` format, and ask the user for unsourced dimensions of a real object; verify the doc structure and token budget tests pass
- [x] 2.2 Update `skill/resume.md` (when `parameters.py` is written) and `prompts/planning.md` (comment format); verify no file still says the file is first written at approval
- [x] 2.3 Update the `documentation/related_projects.md` row for nurb with what is done and what stays open in #437; verify the links resolve

## 3. Integration

- [x] 3.1 Run `uv run pytest tests/`, `ruff check`, `ruff format --check`, `vulture` and `pylint src`; all pass
