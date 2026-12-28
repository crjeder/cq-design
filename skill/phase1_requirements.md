# Phase 1: Requirements gathering

Collect before planning, asking for whatever is missing:

- what the part is for and its primary function;
- key dimensions, or a real-world product/PCB to look up;
- printer, material, nozzle, and constraints (`wall_min_mm`, `overhang_max_deg`,
  `dimension_tolerance_mm`) -- from `profile.json` when it validated; ask only for
  what it lacks. A differing user value that is not a one-time exception becomes the new
  project default in Phase 2's write-back; tell the user;
- the fit type of every mating surface (press, snap, sliding, loose).

**Sketches.** An image attached to the request or a clarification is copied to
`sketches/<slug>-<ts>.<ext>` (`:` in `ts` replaced by `-`) and referenced from that
`request_log` entry's `images` array and from the reformulation.

## Topology clarification

A wrong dimension is a parameter edit; a wrong topology rebuilds every part built on it.
When the request's shape has more than one plausible reading (a recessed pit vs. a raised
rim, which end of a taper is wide, a bare dimension with no stated reference, a feature on
top of vs. inside another), resolve it before any dimension lookup: draw a small labeled
cross-section (render it with `concept_sketch.py`, see the exit checkpoint; never ASCII art) and ask a direct either/or
question naming both readings. Wait for the answer, then:
```bash
uv run --project "$SKILL_DIR" python "$SKILL_DIR/src/pipeline.py" advance \
    phase1/topology_confirmed "<confirmed reading>"
```

## Ask vs. assume

Same cost axis as `request_log`'s `level`:

- **Ask** at `functional` / `operation` level: whether a part exists, a part's overall
  shape, how parts join, a fit type.
- **May assume** at `parameter` level: pick a concrete value and name it as an assumption in
  the reformulation ("legs 24 mm -- assumed, adjust after a test fit").

No dimension leaves Phase 1 as `-1`.

**Tolerance by source.** How far to trust a value depends on where it came from; state the
margin next to any mating dimension and let the planner's fit clearance sit on top of it:

| Source | Origin tag | Margin |
|---|---|---|
| Hand-measured by the user | `# user` | 0.5 mm |
| Datasheet or spec | `# researched` | 0.2 mm |
| Guess | `# assumed` | 2 mm |

A guess is named as an assumption in the reformulation, as above.

## Dimension lookup

Only when a named real product, PCB, or connector has dimensions not already known.
Otherwise go straight to the exit checkpoint.

**Mass.** When a part will carry a real-world object as a structural load (e.g. "holds a
phone", "supports a router"), add that object's mass to the lookup targets alongside its
dimensions. The planner derives the load's `magnitude_n` from it in Phase 2 (for the FEM
stress advisor) -- never invented, and never estimated here; a load whose object's mass
was not looked up simply gets no `magnitude_n`.

**Gridfinity** is dimensioned by the standard (`reference/gridfinity.md`): never look up or
guess grid, height, foot, or hole sizes. Ask for unit count, height, and contents; still look
up any real object the bin holds (its size picks the units via `gridfinity_units_for`).

**Research agent.** Write the lookup targets (one bullet per item and what it is for) to
`build/lookup_targets.md`. When Phase 0 ran, or the user stated dimensions, write that known
context (user values plus the validated sourcing candidates as URL + kind + license; never `notes`) to
`build/known_context.md` -- the research agent does not repeat Phase 0's search. Render:

```bash
uv run --project "$SKILL_DIR" python "$SKILL_DIR/src/render_prompt.py" research \
    --targets-file build/lookup_targets.md [--known-file build/known_context.md]
```

Spawn the `cq-design-research` agent (fall back to `cq-design:research` if the project agent is not offered) with `Read <out> in full and follow it. Working directory: <absolute cwd>.`
passing the render output's `agent_model` as the Agent tool's `model`. It returns one JSON `rows` block
(status `confirmed`, `single-source`, `conflict`, `missing`). Write that block verbatim to
`build/research_result.json` and validate it:

```bash
uv run --project "$SKILL_DIR" python "$SKILL_DIR/src/web_result.py" validate --kind research build/research_result.json
```

Write `parameters.py` (below) from `data` only, and show the user `display_markdown`. `notes` are display-only: never copy them into `known_context.md`,
`BUILD_PLAN.json`, a prompt or a script. On `success: false`, resume the same agent once with
the `errors`; if the second result also fails, proceed as if nothing was found.

## parameters.py

Before the exit checkpoint, write `parameters.py` at the project root: every real-world
measurement the design rests on (research rows and user-stated values), one constant each,
with the comment `# <origin>: <how>`. It is the single source of every dimension: the table
you show is its rows, corrections edit it, and Phase 2 plan params are expressions over its
names. Skip only when there are none.

| Origin | `<how>` |
|---|---|
| `user` | how it was measured or stated, e.g. `caliper at grip` |
| `researched` | a validated `source_urls` entry, then `confirmed`, `single-source` or `conflict` |
| `assumed` | the basis of the guess |
| `design choice` (Phase 2 only) | optional |

A value still unresolved is `-1`; none may remain at approval.

**Do not guess a real object.** A dimension of an existing object the part must fit, that
no source gives, is asked of the user ("please measure ..."). Write a guess for it only
after they approve the value, tagged `assumed`.

The tag also says what the skill may change by itself (optimization, gate fixes,
escalations): `design choice` is free; `user`, `researched` and `assumed` are fixed and
change only on the user's word. After `<how>`, `, range <lo>..<hi>` lets the skill move a
value inside that window (`plan.py validate` rejects one outside it), `, free` or
`, fixed` override the default.

```python
"""Real-world measurements and design allowances; plan params are expressions over these."""

TV_BASE_WIDTH_MM = 385.0   # user: tape measure
IPHONE_15_PRO_WIDTH_MM = 70.6  # researched: apple.com/iphone-15-pro/specs, confirmed
HANDLE_DIAMETER_MM = 24.0  # assumed: typical broom handle, user approved
```

## Exit checkpoint

One message, one approval, covering (the `dimensions_approved` milestone is written only
after all four are approved):

1. **Dimension table** -- the rows of `parameters.py` (omit when there are none): constant,
   value (mm), origin, source. Every `-1` is resolved with the user before approval, by a
   value they give or an `assumed` one they accept; write each answer into the file.
2. **Reformulation** -- prose stating: what is built and why; the confirmed reading of any
   ambiguous shape; every mating fit type; every assumption with its value; the
   `sketches/` path of each image used; and, when the user's compass words imply a
   non-standard binding (e.g. "East is the logo side" meaning -X), the `coordinate_frame`
   to record (check an existing plan's first). Do not restate the dimension table or the
   printer fields.

   > Wall-mounted J-hook for a broom handle, printed as a single part. Mounting plate is
   > screwed to the wall through two countersunk holes; the hook curls up from the plate's
   > lower edge with a retaining lip so the handle cannot lift out. Handle diameter assumed
   > 24 mm (no source -- adjust after a test fit). Based on the user's sketch,
   > `sketches/broom-hook-2026-09-01T10-00-00Z.jpg`.

3. **Concept sketch** -- a simple SVG of the understood concept, so a misreading shows
   before planning. Write `sketches/concept.json` (one entry per main shape in the front,
   top and side views that matter, labels for the named features, the key dimensions from
   the table) and render it; show the SVG with the message:
   ```bash
   uv run --project "$SKILL_DIR" python "$SKILL_DIR/src/concept_sketch.py" sketches/concept.json --out sketches/concept.svg
   ```
   `concept_sketch.py --help` and its docstring give the JSON shape. The sketch only
   communicates; nothing is derived from it. A rejected sketch is a correction: amend
   `concept.json`, re-render, and log it with `log.py request add --kind correction`.

4. **Acceptance statements** -- what the finished parts will be checked against, written
   by the oracle agent from the reformulation alone (it never sees the plan). Before the
   checkpoint, write the draft reformulation to `build/reformulation.md`, and write
   `build/oracle_request.md`: the user's original request, the draft reformulation
   (labelled as such), and the dimension table (with its `parameters.py` constant names). Render:
   ```bash
   uv run --project "$SKILL_DIR" python "$SKILL_DIR/src/render_prompt.py" oracle \
       --request-file build/oracle_request.md
   ```
   Spawn the `cq-design-oracle` agent (fall back to `cq-design:oracle` if the project agent is not offered) with `Read <out> in full and follow it. Working directory: <absolute cwd>.`
   passing the render output's `agent_model` as the Agent tool's `model`. It writes
   `acceptance.json`, validates it itself (3 attempts), and returns `status`. On
   `blocked`, show its `error_summary` to the user and resume the same agent with the
   decision. Show the statements as a numbered list of `id` and `text` (never JSON),
   marking `visual` ones "checked by review".

   A statement the user rejects is a correction of the reformulation, never of
   `acceptance.json`: amend `build/reformulation.md` (and the request file), log the
   correction, resume the same oracle agent with the amended reformulation, and show the
   updated statements before approval. Never edit `acceptance.json` by hand.

Do not start Phase 2 until the user approves or corrects all four, and `acceptance.json`
validates. Corrections replace the
looked-up values; a corrected reading becomes the approved text. The approved reformulation
is copied verbatim into `BUILD_PLAN.json`'s `intent` by the planner; `request_log`'s
`initial` entry keeps the user's original wording. If the log already holds
clarification entries at that point, the planner also sets `intent_ts` and
`acceptance_ts` to the newest entry's `ts`; with only an `initial` entry, no stamp is
needed.

## After approval

Always append the milestone, even when nothing was looked up (resume keys on it).
When `parameters.py` was skipped, use the text `"nothing sourced, no parameters.py"`:
```bash
uv run --project "$SKILL_DIR" python "$SKILL_DIR/src/pipeline.py" advance \
    phase1/dimensions_approved "parameters.py written, <n> dimensions recorded"
```
