# Build Journal

## Purpose

TBD - Defines requirements for the append-only `build/journal.md` milestone log that
records durable pipeline facts as they are established, and lets an interrupted run
resume without re-doing completed work.
## Requirements
### Requirement: A milestone journal is appended as facts are established

The skill SHALL maintain an append-only markdown file `build/journal.md` in the
caller's working directory. One line SHALL be appended at the moment a durable fact is
established -- never batched to the end of a phase, and never rewritten or reordered
afterwards.

A durable fact is one that cannot be recomputed from the on-disk artifacts: a user
decision or approval, a research verdict, or the acceptance state of a part. Each line
has the form:

```
- <phase>/<milestone>: <one line stating the fact>
```

The skill SHALL create `build/` at pipeline start (before Phase 0), not at Phase 3.

#### Scenario: Dimension table approved

- **WHEN** the user approves the Dimension validation checkpoint table
- **THEN** a `- phase1/dimensions_approved:` line is appended to `build/journal.md`
  in the same turn, before Phase 2 begins

#### Scenario: Journal is append-only

- **WHEN** a later milestone supersedes an earlier one (e.g. a part is rebuilt after a
  correction)
- **THEN** a new line is appended recording the new state, and the earlier line is left
  untouched

#### Scenario: Facts already on disk are not journalled

- **WHEN** a milestone's content is fully recoverable from `BUILD_PLAN.json`,
  `parameters.py`, `build/*.py`, or `build/attempts.jsonl`
- **THEN** the journal line names the milestone and points at that artifact rather than
  duplicating its content

### Requirement: Every phase records its user-decision milestones

Each phase SHALL append a journal line for each of its milestones:

| Phase | Milestones |
|-------|-----------|
| 0 | rung decision with the chosen source and its license verdict |
| 1 | topology reading confirmed; dimension table approved (with `parameters.py` written) |
| 2 | plan written and validated; plan approved by the user |
| 3 | per part: stub checkpoint approved, part accepted (progressive review or audit pass), escalation outcome with the user's hint; design approval checkpoint approved; print orientation chosen; model exported; quality gate result |
| 4 | delivered |

#### Scenario: Part accepted mid-build

- **WHEN** a part passes its Implementation audit
- **THEN** a `- phase3/part_accepted:` line naming the part id is appended before the
  next part's loop starts

#### Scenario: User hint given at escalation

- **WHEN** the user supplies a hint for a blocked builder
- **THEN** the hint is recorded verbatim in the journal line, so a resumed session can
  re-apply it without re-asking

### Requirement: A log.py journal append command writes journal lines

The system SHALL provide `src/log.py`, a stdlib-only script whose `journal append`
subcommand (`log.py journal append <journal_path> <key> <text>`) appends exactly one line
of the form `- <key>: <text>` to `<journal_path>`, where `<key>` is a `<phase>/<name>`
string (e.g. `phase0/restart`). The command SHALL create `<journal_path>` if it does not
yet exist, and SHALL NOT rewrite, reorder, or remove any existing line. It SHALL refuse,
with exit code 1 and without writing, any key whose base (the part before `:`) is a
`pipeline.py` milestone, and its error SHALL name `pipeline.py advance`: milestones are
written only by `pipeline.py advance`, which checks prerequisites and adds the `b1=` and
`sha=` records.

#### Scenario: Appending a restart marker
- **WHEN** `log.py journal append build/journal.md phase0/restart "again"` is run
- **THEN** the line `- phase0/restart: again` is appended to `build/journal.md`, and any
  lines already in the file are unchanged

#### Scenario: Pipeline milestone refused
- **WHEN** `log.py journal append build/journal.md phase2/plan_approved "ok"` is run
- **THEN** it exits 1, the journal is unchanged, and stderr names `pipeline.py advance`

#### Scenario: File does not yet exist
- **WHEN** `log.py journal append` is run with a non-milestone key against a path with no
  existing file
- **THEN** the file is created containing exactly the one appended line

#### Scenario: Repeated key
- **WHEN** a later call appends a line whose key was already used earlier in the file
- **THEN** the new line is appended after the existing lines; the earlier line is left
  in place, not replaced

### Requirement: An interrupted run resumes from the journal

When the skill is invoked in a working directory where `build/journal.md` already
exists, the skill SHALL run `pipeline.py status` (which reads the journal and the on-disk artifacts) before doing any
other pipeline work, present a short summary of what is already done, what is void or stale, and where it will
resume (`allowed_next`), and ask the user to confirm resuming or start over. The skill SHALL NOT re-run
a phase whose milestone `status` reports as done, and SHALL NOT count a milestone line `status` reports as void.

#### Scenario: Resume after interruption during the part loop

- **WHEN** a session starts in a directory whose journal records an approved plan and
  two of four parts accepted
- **THEN** the skill reports the two accepted parts, does not re-run Phase 1 or Phase 2,
  and resumes the part loop at the third part after the user confirms

#### Scenario: User chooses to start over

- **WHEN** the user declines to resume
- **THEN** the skill appends a `- phase0/restart:` line, starts the pipeline from the
  top and continues appending to the existing journal rather than truncating it, and a
  later resume considers only milestones after the last `phase0/restart` line

#### Scenario: Journal absent

- **WHEN** no `build/journal.md` exists in the working directory
- **THEN** the skill starts at Phase 0 as usual and creates the journal on its first
  milestone

#### Scenario: Void or stale milestone on resume

- **WHEN** `status` reports a recorded milestone as void or a part as stale
- **THEN** the summary names it, and the run resumes at the earliest step `allowed_next` lists rather than trusting the line

### Requirement: Milestone-completing scripts append their own journal line

`plan.py validate` (`plan_written`) and `write_assembly.py` (`assembly_written`) SHALL append their milestone to `build/journal.md` on success when that file exists, using the existing journal format and skipping an identical existing line. The skill prose SHALL NOT instruct a separate Bash call for these two milestones. Other milestones (user decisions, orientation, gate result, delivery) keep an explicit append.

#### Scenario: Validate writes the milestone
- **WHEN** `plan.py validate` succeeds with a journal path available
- **THEN** a `plan_written` line is appended exactly once

#### Scenario: Failure writes nothing
- **WHEN** the script fails
- **THEN** no milestone line is appended

#### Scenario: Repeated run
- **WHEN** the same script succeeds twice with the same outcome, or no journal file exists
- **THEN** the journal does not gain a duplicate line
