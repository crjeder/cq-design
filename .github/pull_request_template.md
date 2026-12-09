## Summary

<!-- What changed and why, in 1-3 sentences. -->

## Related

<!-- OpenSpec change (openspec/changes/<name>), issue, or "none". -->

## Type

- [ ] Feature
- [ ] Fix
- [ ] Refactor
- [ ] Docs / skill prompt
- [ ] Build or tooling

## Checklist

- [ ] `uv run pytest tests/` passes (or list the subset that covers this change under Testing)
- [ ] New or changed `src/` script has a JSON contract entry in `reference/scripts.md` (or `evals/README.md`) and a line in `FILES.md`
- [ ] No renamed or removed keys in the `run_cadquery_model.py` JSON contract
- [ ] Prompt rules that a script can enforce are in the script, not `SKILL.md` / `skill/`
- [ ] Specs or design notes updated if behaviour changed

## Testing

<!-- Commands run and results. For geometry changes, note which part or STL was checked and how. -->

## Notes for reviewers

<!-- Risks, follow-ups, or anything deliberately left out. Delete if none. -->
