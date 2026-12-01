## REMOVED Requirements

### Requirement: Authoring guidance states goals, not enumerated craft steps
**Reason**: Superseded. `prompts/part.md` is now a step-list contract over `Part`; the
craft-prose it governed (maintainability, selector use, build order) no longer exists.
**Migration**: None. `prompts/part.md` is the authority.

### Requirement: Contract rules stay enumerated and machine-checkable
**Reason**: Superseded. The rules it lists (flat blocks import, `PARAMETERS` block,
`cq_verify` guards, hand-called `pin_hinge`) were replaced by the `Part` step API, whose
steps are checked at run time.
**Migration**: Contract rules live in `prompts/part.md` "Contract rules" and are enforced
by `script_lint.py --step` and the step checks.

### Requirement: The authoring frame is the author's choice
**Reason**: Superseded. The prompt defines build pose, assembly pose, and print pose and
the `placement` handback; see `pose-terminology` and `assembled-pose-handback`.
**Migration**: Use `pose-terminology` and `assembled-pose-handback`.

### Requirement: Comments carry constraints, not narration
**Reason**: Superseded. Rule 5 of `prompts/part.md` states the comment rule directly, and
the rationale lives in the plan entry (`engineering-rationale`).
**Migration**: None. `prompts/part.md` rule 5 is the authority.

### Requirement: The builder holds the specified scope
**Reason**: Superseded. The scope statement is in the opening of `prompts/part.md`.
**Migration**: None. `prompts/part.md` is the authority.

### Requirement: A retry edits what the error names
**Reason**: Superseded. Retry behavior is now owned by the builder agent and the
`subagent-orchestration` flow, not by `prompts/part.md`.
**Migration**: Use `subagent-orchestration` and `prompts/builder.md`.

### Requirement: Modal language is reserved for checkable contracts
**Reason**: Superseded. The prompt carries a single remaining uppercase modal (the
rationale `check` rule), and the spec adds no further enforcement.
**Migration**: None.
