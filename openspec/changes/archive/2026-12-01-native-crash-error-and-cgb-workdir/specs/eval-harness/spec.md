## ADDED Requirements

### Requirement: CADGenBench runner rejects a run directory under .claude

`evals/cadgenbench_run.py` SHALL exit non-zero before generating any fixture when
`--run-dir` resolves to a path containing a `.claude` component, and SHALL print the reason.

#### Scenario: Run dir under .claude
- **WHEN** `--run-dir` is `D:/x/.claude/worktrees/w/run1`
- **THEN** the runner exits non-zero without creating `_work/`

#### Scenario: Run dir elsewhere
- **WHEN** `--run-dir` has no `.claude` component
- **THEN** the runner proceeds as before
