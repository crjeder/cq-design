# Visual Self-Review

## Purpose

Defines requirements for a visual self-review step in the Phase 3 part loop, where Claude inspects each rendered preview against design intent (via a structured checklist) before a part is marked done, records `visual_mismatch` findings, and surfaces review outcomes to the user.
## Requirements
### Requirement: Part loop performs a visual self-review before a part is marked done

During the Phase 3 part loop, after a part passes geometry validation and a preview PNG is produced, Claude SHALL visually inspect the rendered preview against the design intent before marking the part done. A part SHALL only be considered done when geometry validation passes AND the visual self-review confirms the render matches intent.

#### Scenario: Geometry passes and render matches intent
- **WHEN** `run_cadquery_model.py` returns `success: true` with no blocking errors and a preview PNG, and the visual self-review finds no mismatch
- **THEN** the part is marked done, its `geometry.bbox` is recorded, and the loop advances to the next part

#### Scenario: Geometry passes but render does not match intent
- **WHEN** geometry validation passes but the visual self-review finds the render does not match the design intent (wrong shape, missing or misplaced feature, mirrored cutout, wrong proportions)
- **THEN** the part is NOT marked done, a `visual_mismatch` finding describing the discrepancy is recorded, and (if the attempt budget is not exhausted) the loop retries with a targeted fix driven by that description

#### Scenario: Geometry fails
- **WHEN** geometry validation returns a blocking error
- **THEN** the geometry error is handled first and the visual self-review is skipped for that attempt

### Requirement: visual_mismatch is a documented loop finding

The `visual_mismatch` finding SHALL be documented in the SKILL error-handling reference with its meaning and corrective action. It SHALL be recorded by Claude within the part loop and SHALL participate in the same retry budget as geometry errors. It SHALL NOT be emitted by `run_cadquery_model.py` (the wrapper JSON contract is unchanged).

#### Scenario: visual_mismatch documented in error reference
- **WHEN** a reader consults the SKILL error-handling reference table
- **THEN** `visual_mismatch` appears with its meaning and the corrective action (re-examine intent, fix the responsible parameter or geometry)

#### Scenario: Wrapper contract unchanged
- **WHEN** `run_cadquery_model.py` runs a model
- **THEN** its JSON output keys and error types are unchanged and contain no `visual_mismatch` entry

### Requirement: Visual review outcome is surfaced to the user

When a part is marked done, Claude SHALL display the reviewed preview PNG. When the attempt budget is exhausted with an unresolved `visual_mismatch`, Claude SHALL summarize the remaining mismatch to the user and ask conversationally how to proceed (provide a hint, accept as-is, or skip the part).

#### Scenario: Done part shows its preview
- **WHEN** a part is marked done
- **THEN** the reviewed preview PNG is displayed to the user

#### Scenario: Unresolved mismatch after retries
- **WHEN** the attempt budget is exhausted and a `visual_mismatch` remains
- **THEN** Claude summarizes the mismatch and asks the user how to proceed

### Requirement: Every verification answer cites the view it was judged from

Each verification question SHALL be answered against a specific rendered view (an
orthographic panel, the isometric, or a named section file), and the answer SHALL cite
that view. When no already-rendered view shows the geometry a question is about (for
example an internal feature or a body junction with no section through it), Claude
SHALL render the needed section or detail view before answering. An answer that cannot
cite a view actually showing the relevant geometry SHALL NOT count as a pass.

#### Scenario: Answer cites a view

- **WHEN** a question about a top-face boss is answered
- **THEN** the answer cites the Top panel (or a section/detail through the boss) as the
  view it was judged from

#### Scenario: Missing view is rendered before answering

- **WHEN** a question concerns an internal feature and no rendered section crosses it
- **THEN** the required section is rendered first and the answer cites that section;
  the question is not passed on an uncitable answer

### Requirement: Connectedness is a mandatory invariant answered against sections

The single-connected-body invariant SHALL be evaluated for every part. When the
builder's contract carries a passing step report, the invariant SHALL be answered by the
report's `solids == 1` plan probe and the auditor prompt SHALL NOT ask it as a visual
question. Without a passing step report, it SHALL be answered against section views
that cross the part's body junctions -- not exterior or isometric panels alone, which
can overlap in projection and read as connected when they are not. The deterministic
`disconnected_body` wrapper error remains the blocking gate in both cases.

#### Scenario: Step report settles connectedness
- **WHEN** a part is audited with a passing step report
- **THEN** the audit prompt contains no connectedness question and the audit records
  connectedness as settled by the step report

#### Scenario: Disconnection visible only in section

- **WHEN** a part without a passing step report renders as separate solids that overlap
  in the exterior projection
- **THEN** the connectedness invariant is answered against a section crossing the
  junction, the answer is "no", and a `visual_mismatch` is recorded

#### Scenario: Connectedness invariant runs for every part

- **WHEN** any part is reviewed
- **THEN** the single-connected-body invariant is evaluated, by the step report or by
  sections, regardless of the part's declared features

### Requirement: Review-input artifacts are not overwritten before the review reads them

The review SHALL read the rendered files it depends on -- the default tile and its
section/detail files for the attempt under review -- before any subsequent render can
overwrite them. The renderer SHALL write to stable per-part names and the loop SHALL
consume those files within the same attempt, so a review is never conducted against a
stale or absent image.

#### Scenario: Review reads the current attempt's render

- **WHEN** a part is re-rendered on a new attempt
- **THEN** the review for that attempt reads the files produced by that attempt, and
  no earlier or later render leaves the reviewed image missing or overwritten

### Requirement: Numbers-demanding engineering rows for load-bearing parts

The review question bank SHALL include an engineering row class, generated for parts
that meet the engineering-rationale trigger (a declared plan `load`, or load-bearing
blocks/archetype). Each engineering row SHALL demand a value and its threshold - e.g.
"What is rib thickness / wall thickness? Is it <= 0.6?", "What is the snap-arm strain
at full deflection vs. the material allowable?" - rather than a judgment question.
Engineering rows SHALL be answered by citing the script's PARAMETERS values, the part's
`engineering_rationale` entry in `BUILD_PLAN.json`, or the wrapper's `geometry` JSON (not
a rendered view); the checklist SHALL state explicitly that the view-citation rule applies
to visual rows only, and that numeric rows cite the parameter or geometry value the number
came from. An engineering row whose re-derived value contradicts the part's
`engineering_rationale`, or exceeds its threshold, SHALL be a recorded finding that blocks
the pass, like any failed question.

#### Scenario: Ribbed load-bearing part

- **WHEN** a part with ribs and a declared load is reviewed
- **THEN** the questions include a rib-thickness-to-wall ratio row answered with the
  actual parameter values and the <= 0.6 threshold, citing the parameters used

#### Scenario: Rationale contradicted at review

- **WHEN** re-deriving an engineering row's value from the script's parameters gives
  a result that exceeds the stated allowable, though the part's `engineering_rationale`
  claimed it passed
- **THEN** the review records a finding naming the row and the discrepancy, and the
  part is not passed on that attempt

#### Scenario: Non-load-bearing part

- **WHEN** a part that does not meet the engineering-rationale trigger is reviewed
- **THEN** no engineering rows are generated for it and the visual rows are
  unaffected

### Requirement: The review reports every observed discrepancy, not only failing answers

The visual review SHALL report every discrepancy it observes, each carrying a
confidence and a severity, and SHALL NOT withhold an observation because it is
low-confidence or judged minor. The checklist SHALL state that the fix decision
filters findings, not the review. A finding recorded as advisory SHALL be
reported and displayed but SHALL NOT by itself fail a question or consume a
retry attempt; a finding that answers a checklist question "no" remains a
blocking `visual_mismatch` exactly as before.

#### Scenario: Low-confidence observation is still reported

- **WHEN** the reviewer notices a possible discrepancy it is not confident about,
  and every checklist question still answers "yes"
- **THEN** the discrepancy is recorded as an advisory finding with its confidence
  and severity, the part still passes the review, and no retry is consumed

#### Scenario: Advisory findings are surfaced

- **WHEN** a part passes its review with one or more advisory findings
- **THEN** they are displayed to the user alongside the reviewed views, grouped
  separately from any failed question

#### Scenario: Blocking semantics unchanged

- **WHEN** a checklist question is answered "no"
- **THEN** a `visual_mismatch` finding naming that question, its cited view, and
  the discrepancy is recorded, and it participates in the retry budget as before

#### Scenario: Advisory findings stay out of the fix prompt

- **WHEN** a targeted fix is driven by a failed question
- **THEN** the correction addresses the failed question, and advisory findings are
  not folded into it as additional work

### Requirement: The progressive review checks the render against the user's own words

During the progressive-mode Phase 3 part loop, the question-driven visual
self-review SHALL include a request-conformance question class in addition to the
plan-derived questions and the universal invariants. The questions SHALL be
generated from the scoped `request_log` text for the part (the `initial` entry plus
every entry `log.py request search --query <part id or name>` matches, or entries
whose typed `targets` name the part once those exist), each answered against a
specific cited view. When `BUILD_PLAN.json` carries no `request_log`, this question
class is omitted and the review proceeds unchanged.

#### Scenario: Request-conformance question generated

- **WHEN** an inline part is reviewed and its scoped `request_log` text names a
  feature placement or form
- **THEN** the review includes a yes/no question checking the render against that
  wording, answered against a cited view

#### Scenario: No request_log

- **WHEN** the plan has no `request_log`
- **THEN** no request-conformance questions are generated and the plan-derived
  questions and universal invariants are unaffected

### Requirement: Request-conformance mismatches follow the advisory-vs-blocking rule

A request-conformance question answered "no" SHALL be recorded as an advisory
finding -- reported and displayed to the user, but not failing the review, not
consuming a retry attempt, and not folded into a targeted fix prompt -- UNLESS the
same discrepancy also answers a plan-derived question or universal invariant "no",
in which case it is a blocking `visual_mismatch` exactly as today, with the request
text cited as supporting evidence.

#### Scenario: Request mismatch, all other questions pass

- **WHEN** a request-conformance question answers "no" and every plan-derived
  question and universal invariant answers "yes"
- **THEN** an advisory finding is recorded with its cited view, the part is marked
  done, and no retry is consumed

#### Scenario: Request mismatch that also fails a plan question

- **WHEN** the discrepancy also answers a plan-derived question or universal
  invariant "no"
- **THEN** a blocking `visual_mismatch` is recorded citing both the failed question
  and the contradicted request text, and it participates in the retry budget

### Requirement: Audit prompt names preview panels with the renderer's camera labels
The audit prompt (`prompts/audit.md`) SHALL describe the 2x2 preview tile using the same panel titles and camera directions `src/preview.py` renders: "Viewed from South (looking North)" top-left, "Viewed from West (looking East)" top-right, "Viewed from above (looking down)" bottom-left, and isometric bottom-right. It SHALL NOT describe the front panel as looking along -Y.

#### Scenario: Front panel direction matches the render
- **WHEN** `prompts/audit.md` is rendered
- **THEN** its panel description names the top-left panel "Viewed from South (looking North)" and contains no "looking -Y"

#### Scenario: Mirroring check uses the correct handedness
- **WHEN** the auditor checks an `interfaces[]` entry on the East wall in the top-left panel
- **THEN** the prompt's camera description places East on the viewer's right, matching the rendered image

### Requirement: Probe-settled feature questions are dropped from the audit
When the builder's contract carries a passing step report, `render_prompt.py audit`
SHALL omit questions about the presence, position and through-continuity of plan
interfaces that have a plan-owned probe in that report, and SHALL keep questions for
interfaces listed under `unprobed_interfaces`.

#### Scenario: Probed bore is not asked
- **WHEN** a screw-mount interface with `position_mm` has a passing plan probe
- **THEN** the audit prompt has no question about that bore's presence or depth

#### Scenario: Unprobed interface is still asked
- **WHEN** an interface has no `position_mm` and appears under `unprobed_interfaces`
- **THEN** the audit prompt keeps its feature question


### Requirement: Geometry-changing fix rounds re-view the edited feature

After a `fix` round that changed a part's geometry and was kept, the builder SHALL render
and inspect the edited feature with `--feature` / `--detail` views. The auditor SHALL be
re-run only when the part has a `visual`-kind acceptance statement or the builder reports a
mismatch. A reverted round or a `re_export` round SHALL NOT trigger a re-view.

#### Scenario: Kept geometry fix is re-viewed
- **WHEN** a `fix` round is kept and its edit changed geometry
- **THEN** the builder views the edited feature and reports any `visual_mismatch` before the gate is accepted

#### Scenario: Reverted or export-only round skips re-view
- **WHEN** a round is reverted to `accepted`, or its action is `re_export`
- **THEN** no re-view is performed
