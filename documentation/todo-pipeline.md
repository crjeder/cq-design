# Pipeline enforcement -- details

Tasks: [TODO.md](../TODO.md).

### LLM skipped the pipeline on an edit run

LLM didn’t follow the full cq-design pipeline. Its working folder has no BUILD_PLAN.json and no build/: just a part.py and two STEP files in out/ (model.step and part.step). The editing run seems to have taken a shortcut. It may need a prompt change if you want editing tasks to go through the real skill.
fix: let the program own the pipeline not the llm. exeption for edits.
Low priority, superseded by the pipeline state machine (`src/pipeline.py`). Only seen in the benchmark edit tasks. Unchecked: whether those runs invoke `cq-design:edit` at all; if not, it is a harness issue, not a skill defect.

### Process hygiene and install checks

From the text-to-cad survey (2026-10-16; scripts and limit tables not read -- check the source before adopting).

Process hygiene (from their `AGENTS.md`): done, see `tests/test_process_hygiene.py` and [DONE.md](DONE.md). Install checks remain open.

