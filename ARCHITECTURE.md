# Sub-agent pipeline architecture

Architecture of the cq-design sub-agent pipeline (implemented; the diagram is a reading
aid, the contract is `src/milestones.py` + `src/pipeline.py`, see "Pipeline order").
Purpose: clean state per role, less main-session context pressure, per-role
model routing (strong model for planning, cheaper model for part authoring).

Two forces determine every agent boundary:

1. **User interaction** - sub-agents cannot talk to the user. Every checkpoint
   (dimension table, plan approval, design approval, build-stage checkpoints,
   hint requests) MUST live in the main session.
2. **Context weight** - web page snapshots and preview PNGs are the heavy
   payloads. They belong inside the agent that consumes them, so they never
   accumulate in the main session.

```mermaid
---
config:
  layout: dagre
---
flowchart TB
    subgraph MAIN["MAIN SESSION - orchestrator. Owns every user checkpoint. Holds only: plan, verdicts, tables, final preview paths."]
        RUNG0{"Phase 0: classify<br>the five-rung ladder"}
        REQ["Phase 1: requirements Q&A,<br>topology clarification"]
        CK1{"Dimension table<br>approved?"}
        CK2{"BUILD_PLAN.json<br>approved?"}
        ROUTE{"Per part:<br>staged or one run?"}
        PROG["Stage checkpoint:<br>user reviews the stage renders"]
        HINT["Attempts exhausted:<br>ask user - hint / accept / skip"]
        CK3{"Design approval:<br>user reviews all renders"}
        FINISH["Deterministic finish - programs, no LLM:<br>print orientation, model export +<br>whole-model checks (kinematic, plate<br>clearance, keep-out), quality gate, deliver"]
    end

    SOURCING["SOURCING AGENT<br>web search, Thingiverse/Printables/MakerWorld,<br>reads descriptions/comments/license.<br>Returns validated JSON only (web_result.py) -<br>page snapshots die here."]
    RESEARCH["RESEARCH AGENT<br>web search, spec pages, community models,<br>measure_stl reverse-engineering.<br>Returns validated JSON only (web_result.py) -<br>page snapshots die here."]
    PLANNER["PLANNER AGENT - strong model (Fable/Opus)<br>rendered prompts/planning.md in,<br>BUILD_PLAN.json out.<br>Topology errors cost a full rebuild,<br>so this is where model strength pays."]
    PV["plan.py validate<br>(program)"]
    BUILDER["PART BUILDER AGENT x N - cheaper model (Sonnet),<br>parallelizable. One agent per part.<br>Internal loop, max 3 attempts:<br>write - lint - validate - render - self-check.<br>Draft and refine are ONE agent: retries keep<br>memory of what already failed.<br>Images and retry noise die here."]
    DET["script_lint.py,<br>run_cadquery_model.py<br>(programs)"]
    AUDITOR["IMPLEMENTATION AUDITOR AGENT<br>fresh context - never sees the scripts.<br>Judges plan entry vs rendered views,<br>answers the visual checklist citing views.<br>Deterministic backstop: feature_presence_check.py"]

    SOURCING --> RUNG0
    RUNG0 -- "rung 5: nothing usable" --> REQ
    RUNG0 -- "rung 3: mesh fits as-is,<br>vetted + user confirms" --> FINISH
    REQ --> RESEARCH --> CK1
    CK1 -- "corrections" --> RESEARCH
    CK1 -- "approved" --> PLANNER --> PV
    PV -- "schema / inventory errors" --> PLANNER
    PV -- "valid" --> CK2
    CK2 -- "edits" --> PLANNER
    CK2 -- "approved" --> ROUTE
    ROUTE -- "stages from review_policy<br>or user override" --> BUILDER
    BUILDER -- "stage_ready" --> PROG
    PROG -- "approve / change / finish:<br>RESUME the same agent" --> BUILDER
    BUILDER <--> DET
    BUILDER -- "blocked after 3 attempts" --> HINT
    HINT -- "hint: RESUME the same agent,<br>attempt context intact" --> BUILDER
    BUILDER -- "part passed" --> AUDITOR
    AUDITOR -- "visual_mismatch: named question<br>+ cited view" --> BUILDER
    AUDITOR -- "all questions pass" --> CK3
    CK3 -- "change request" --> BUILDER
    CK3 -- "approved" --> FINISH
    FINISH -- "orientation demands a<br>geometry edit" --> BUILDER

    style REQ fill:#FFE0B2,stroke:#FF6D00
    style RUNG0 stroke:#f87171,fill:#fef2f2
    style CK1 stroke:#f87171,fill:#fef2f2
    style CK2 stroke:#f87171,fill:#fef2f2
    style CK3 stroke:#f87171,fill:#fef2f2
    style ROUTE stroke:#f87171,fill:#fef2f2
    style HINT fill:#FFE0B2,stroke:#FF6D00
    style PROG fill:#FFE0B2,stroke:#FF6D00
    style SOURCING stroke:#818cf8,fill:#eef2ff
    style RESEARCH stroke:#818cf8,fill:#eef2ff
    style PLANNER stroke:#818cf8,fill:#eef2ff
    style BUILDER stroke:#818cf8,fill:#eef2ff
    style AUDITOR stroke:#818cf8,fill:#eef2ff
    style PV stroke:#AA00FF,fill:#E1BEE7
    style DET stroke:#AA00FF,fill:#E1BEE7
    style FINISH stroke:#AA00FF,fill:#E1BEE7
```

Legend: indigo = LLM sub-agent, purple = deterministic program, red diamond =
gate, orange = main-session user interaction.

## Pipeline order

`src/pipeline.py` owns the order of the steps (decision A in `documentation/pipeline.md`): it derives the state from `build/journal.md` and the artifacts, reports the allowed next steps and refuses invalid milestones. Claude still authors parts and runs the user checkpoints; resume and the builder's scope read the same `status`.

**Single source of truth:** the `MILESTONES` table in `src/milestones.py`, read by `src/pipeline.py` (live state: `pipeline.py status`). The diagram above, `documentation/pipeline.md` and `skill/phase*.md` describe it and must not add or reorder gated steps on their own; `tests/test_pipeline_docs.py` fails when a milestone is missing from the phase docs or a phase doc names an unknown one.

## Agent roster

| Agent | Model | Input | Output | Why it is an agent |
|---|---|---|---|---|
| Sourcing (`cq-design-sourcing`) | `models.sourcing` (Sonnet) | rendered `prompts/sourcing.md` by `src/render_prompt.py` | candidate table (source, platform, kind, license, notes) | page snapshots across Thingiverse/Printables/MakerWorld/GitHub are huge; main gets a table and classifies it against the five-rung ladder |
| Research (`cq-design-research`) | `models.research` (Sonnet) | rendered `prompts/research.md` by `src/render_prompt.py` | dimension validation table + sources, `parameters.py` values | page snapshots are huge; main gets a table |
| Oracle (`cq-design-oracle`) | `models.oracle` (Sonnet; a different model than the planner, so misreads are less correlated) | rendered `prompts/oracle.md` by `src/render_prompt.py`: original request, draft reformulation, dimension table; NOT the plan | `acceptance.json` (frame-free statements, each citing the intent), shown at the Phase 1 checkpoint | the planner otherwise writes both the design and its own checks; an independent reading makes a dropped requirement a validation error (`plan.py` binding check, gate `oracle` stage) |
| Planner (`cq-design-planner`) | `models.planner` (strong, Opus) | rendered `prompts/planning.md` by `src/render_prompt.py` | `BUILD_PLAN.json` | topology reasoning is the highest-leverage LLM step; a wrong topology is a full rebuild |
| Part builder (x N) (`cq-design-builder`) | `models.part_author` (Sonnet; `"inline"` skips the spawn) | `build/<id>_prompt.txt` = `prompts/builder.md` + `prompts/part.md`, rendered by `src/render_prompt.py` | passing `build/<id>.py`, bbox, preview paths, `attempts.jsonl` rows | contains the render images and retry noise; clean state between parts |
| Implementation auditor (`cq-design-auditor`) | `models.auditor` (Sonnet, vision) | `prompts/audit.md` rendered by `src/render_prompt.py`: plan entry, scoped request text, preview/section PNGs, PARAMETERS values for load-bearing parts, NOT the geometry code | per-question pass/fail with cited views | kills self-review bias - the author never grades its own homework |

Remarks:
- Research: lookup targets need to be researched and improved
- Research: output is a correct and user validated, complete, consistent and coflict free user intent.
- Planner, Builder: invariant is the user intent. any change to the intent starts over the outer loop (at research)
- Auditor: compare agaist intent

## Design rules

- **Draft and refine are one agent.** A separate refiner re-pays the whole
  reference-token cost each round while losing the one thing that makes retries
  cheap: memory of what attempt N already tried. The 3-attempt loop with typed
  error hints stays inside a single builder agent.
- **Two audits, two owners.** "3D-printing failure points" is deterministic
  (`script_lint.py`, `run_cadquery_model.py`, `quality_gate.py`) - programs,
  never agents. The gate holds no agent: it only reports, and repair is the
  builder's resume path. "Is the plan implemented" is the fresh-context LLM audit - the
  single strongest quality argument for the split.
- **Escalation resumes, never respawns.** A builder that exhausts its attempts
  returns `blocked` + error summary; main asks the user; the SAME agent is
  resumed with the hint, so attempt context is preserved exactly when it is
  valuable.
- **Checkpoints resume, too.** A staged part's builder returns `stage_ready`
  after each stage; main shows the renders to the user and resumes the same
  agent with the feedback. Every part therefore gets a builder and an audit, and
  main never loads the references or the images.
- **Orientation is not terminal.** The print-orientation loop can demand
  geometry edits (chamfer an overhang, add a foot); that re-enters the builder
  and re-runs validation + audit for the touched part.
- **Named agents with minimal tools.** `agents/*.md` define each role with a
  `tools:` list and a `model:`; a generic spawn would load every MCP tool
  (about 61k tokens before the prompt). `src/render_prompt.py` writes each
  agent's prompt to a file and prints the configured `model`; main spawns the
  named agent with "read this file and follow it". The installers ship `agents/`
  (local install, no marketplace); the skill is not usable without them.
  `/cq-design:init` also copies them to the project's `.claude/agents/cq-design-<role>.md`,
  since the desktop app ignores `tools:`/`model:` on plugin-loaded agents; spawns prefer
  the project copy and fall back to `cq-design:<role>`.

## Known tensions (measured, not assumed)

- **Cold-start cost vs. context relief.** Each builder re-reads the CadQuery
  Pattern Reference + Anti-Patterns + FDM guidelines. Inline pays that once;
  agents pay it N times - but inline pays image accumulation, which grows
  superlinearly with part count. `evals/run_evals.py` (cost per accepted part,
  first-shot rate, attempts-to-pass) is the acceptance test. No adoption on
  vibes.
- **Cross-part carryover is lost.** Inline, fixing `workplane_drift` on part 1
  makes part 3's author smarter. Mitigation: mine this session's
  `build/attempts.jsonl` error patterns into a one-line "known pitfalls" note
  injected into subsequent builder prompts.
- **Interface consistency across parts.** Two isolated builders authoring a
  mating pair can drift where one inline author would not. The plan's
  `interfaces` entries are the contract; kinematic, plate-clearance, and
  feature-presence checks are the deterministic net. Watch this in the first
  eval runs.
- **Parallel builders** need collision-free telemetry appends and per-part
  preview paths (mostly already true; verify before enabling parallelism).

## Sequencing

Agent instructions live in `prompts/sourcing.md`, `prompts/research.md`, `prompts/oracle.md`, `prompts/planning.md`,
`prompts/builder.md` + `prompts/part.md`, and `prompts/audit.md`; the
`skill/phase*.md` files hold only main-session orchestration.

Model routing finally gives the telemetry `model` field real values (the part
telemetry hook records the executor's actual model per attempt), so the eval harness can prove whether the
routing pays for itself.

