# Design

## Context

See proposal.md. `parameters.py` already holds one commented constant per dimension with an origin tag, plan params are expressions over it, and standalone export and `regen_prompt.py` already carry it. The gate already has `parameters` stages for `-1` and untagged constants.

## Goals / Non-Goals

**Goals:**
- One store of dimensions, using the format that exists.

**Non-Goals:**
- Card files, a `measured()` function, or a script that renders the table.
- Removing values from the `intent` prose. It records what was approved; no build reads dimensions from it.

## Decisions

- **The comment is the card.** `# <origin>: <how>[, range lo..hi|free|fixed]`. Alternative: TOML cards per object, rejected by the user as a second source.
- **`assumed` means provisional.** No new flag.
- **Write before the checkpoint, show from the file.** Removes the transcription step. `build/research_result.json` stays as the research agent's scratch output and is read once, to write the file. The model renders the table; a render script would add code for a four-column copy.
- **`-1` stays the unresolved placeholder** in the unapproved draft, so the existing gate warning and approval rule apply.
- **Warnings only.** Failing on a bare `# user` would stop existing projects from building.
- **Both findings go in the existing traceability stage**, which already parses each constant's comment.

## Risks / Trade-offs

- [The agent writes a made-up source text] -> no script can check truth; the user sees each source in the table they approve.
- [A session ends before approval and leaves a draft `parameters.py`] -> resume keys on the milestone, not the file, so the checkpoint runs again.
