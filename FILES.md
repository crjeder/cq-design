# File Layout

Repository layout, one line per file. Full per-script contract detail lives in
[reference/scripts.md](reference/scripts.md) (`src/`) and [evals/README.md](evals/README.md) (`evals/`).

```
.
  .claude-plugin/        # plugin.json (skills: ["."]) + marketplace.json; repo root is the plugin root
  agents/                # Role agents (sourcing research planner builder auditor oracle): minimal tools + model; installers ship them; init copies to .claude/agents/cq-design-<role>.md
  commands/              # /cq-design:design plan edit init update build render status sync-profile
  src/
    run_cadquery_model.py    # Model runner / DFM wrapper (emits JSON contract)
    run_model_shim.py        # runpy shim that auto-exports `result` to STL
    fillet_probe.py          # Per-edge diagnosis of a failed fillet/chamfer, run by the wrapper
    measure_brep.py          # B-rep measurements, CHECKS evaluator, `measure` CLI
    mesh_gate.py             # CADGenBench-equivalent STEP mesh gate (topology-stitched, closed manifold)
    cq_verify.py             # Construction-time assertions (verify_boolean, verify_feature_bounds, check_workplane, verify_stage, verify_backed, check_fillet/chamfer/ligament, check_cut_depth, check_hole_on_face)
    quality_gate.py          # DFM + geometry/overhang aggregation; report-only
    plan.py                  # BUILD_PLAN.json: `validate` (schema + inventory cross-check),
                             # `summary` (Phase 2 checkpoint Markdown tables), `import-params`
                             # (reconcile a part script's PARAMETERS block back into the plan)
    script_lint.py           # AST-based pre-flight lint for a generated part script (stdlib only)
    script_history.py        # Per-script source log recorded by the run tools; restore/mark targets (stdlib only)
    script_ops.py            # Group commands (new/replace/insert/remove/move) over part and edit scripts, preflighted (stdlib only)
    plan_params.py           # Evaluate BUILD_PLAN.json string params as expressions over parameters.py constants; resolved-param hashes
    concept_sketch.py        # Phase 1 concept sketch: JSON -> SVG (no CadQuery)
    oracle.py                # acceptance.json (oracle statements): `validate`, plan-binding `check`, gate `verify`, round counting
    interface_area.py        # Join area between a placed tool and the body so far (BRep face-in-solid areas); used by Part.place
    probes.py                # Probe kinds on BRep (solid_at/empty_at/ray/bbox), registry, plan-derived probes
    step_worker.py           # Warm step worker: prefix-cached step runs, per-step probe checks, snapshots, stuck rule
    render_prompt.py         # Renders builder/auditor prompts for one part (Phase 3), and the
                              # planner/research agent prompts (Phase 1/2)
    skill_version.py         # Reports the installed commit (.version.json / symlink target / checkout) and diffs it against a repo
    install_check.py         # Reports whether the plugin and the standalone skill are both installed (read-only)
    print_orientation.py     # Computes bed-relative print orientation by minimizing support/overhang cost.
    fin_placement.py        # suggest_fins(): breakaway-fin placements for a print-pose mesh's overhangs (advisory; library only)
    gen_symbols.py          # Writes SYMBOLS.md (public function/class index of src/); `--check` for staleness
    print_finishing.py       # Print-pose helpers: orientation scoring on the finished solid, pose-stability guard
                              # `--speed-model` (toolpath_speed.py) adds a min_print_time mode.
    fem_check.py              # FEM stress advisor (optional `fem` dep group): solves a declared load case,
                              # reports a per-orientation failure index + geometry hint. Never a gate.
    toolpath_speed.py         # Toolpath-speed advisor: corner-sharpness + feature-crowding print-time cost
                              # from an exact CAD-solid section (no slicer, no G-code). Never a gate.
    material_properties.json # Elastic constants + allowables per material (fem_check.py + the injected
                              # Engineering Design Rules.md table; single source for both)
    convert_build123d.py     # Phase 0 sourcing aid: build123d -> CadQuery conversion
    cq_compat.py             # Compatibility shim neutralizing a cq_warehouse shape-copy patch
    init_permissions.py      # Seeds a working directory: .claude/settings.local.json (patterns + hooks), build/stl/preview dirs, default profile.json + skill_config.json
    bundle_project.py        # Copies build.py, lib/ tooling, and the uv project template into a working directory; stamps .bundle_version.json; --check reports staleness
    export_standalone.py     # Minimal per-part deliverable: standalone/ = part scripts + only the helpers they import
    printer_profile_validate.py # profile.json schema validation + field write-back
    orca_profile.py          # Imports OrcaSlicer-family machine/process/filament presets into profile.json; process selection by purpose; snapshot staleness check
    kinematic_check.py       # Whole-model range-of-motion sweep (trimesh + fcl)
    minimal_cutout_search.py # Bisects a part-script parameter to the minimal value clearing a kinematics entry
    plate_clearance_check.py # Whole-model co-plated union clearance check (trimesh + fcl)
    keep_out_check.py        # Whole-model keep-out-zone check (trimesh + fcl)
    assembly_interference_check.py # Whole-model all-pairs rest-pose overlap check (trimesh + fcl)
    interference.py          # Shared static interference primitive (trimesh + fcl + manifold3d)
    edge_treatment_check.py  # Per-part chamfer/fillet rule check (apply-time hook + print-pose classify)
    gridfinity_check.py      # Per-part Gridfinity conformance check (grid/height/foot profile/mating; auto-scoped gate stage)
    feature_presence_check.py # Per-part interfaces[] position assertion
    placement.py             # Assembly-pose placement helper (cq + trimesh)
    mate_chain.py            # Derived pose along a `joints` mate chain from root_part
    units.py                 # Part->unions / keep-out-zone expansion (resolve_unions / resolve_keep_out)
    milestones.py             # MILESTONES table (step order + prerequisites); leaf module shared by pipeline.py and log.py
    pipeline.py               # Pipeline state machine: derive build state from journal + artifacts, status / can / advance, routes design/plan/edit
    freshness.py              # Provenance stamp: hash a part script, compare/write the export manifest
    write_assembly.py        # Assembly writer: assembled-pose per-union + keep-out-zone STLs + manifest (the checks' input); assemble() poses unions
    deliverables.py          # User-facing files, all in print pose: named 3MF, per-union/plate STL, STEP/OBJ/IGES/SCAD (called by build.py)
    estampo_export.py        # estampo.toml writer for `--formats estampo` (pure text; called by deliverables.py)
    build_template.py        # build.py template copied to build/; writes the preferred (or --formats) model files to out/
    claude_envelope.py       # `claude -p` JSON envelope check: output_token_error -> {field, value} when the run hit the output-token cap
    log.py                   # Build-time logs: `attempt` (per-attempt log -> build/attempts.jsonl;
                             # fold_attempts, --hook PostToolUse entry point), `journal` (milestone
                             # log -> build/journal.md, see skill/resume.md), `request` (BUILD_PLAN.json's
                             # request_log: search by keyword/kind/level/target, add a clarification/
                             # correction with an auto-stamped ts)
    token_budget.py          # Prompt-token estimate, builder-prompt trimming caps, per-part budget report
    session_cost.py          # Session transcript -> billed token cost in build/cost.json (Stop hook)
    model_prices.json        # Editable USD-per-MTok table (session_cost.py, evals/run_evals.py)
    regen_prompt.py          # BUILD_PLAN.json + parameters.py + sketches/ -> REGENERATE.md (Phase 4)
    measure_stl.py           # Geometry feature extractor (trimesh + numpy)
    fetch_stl.py             # Bounded reference-STL download into build/refs/
    web_result.py            # Validates sourcing/research agent JSON; typed data + display table
    diff_models.py           # Two-STL diff: volume summary JSON + PNG/GLB of B with faces red (volume lost) / green (gained)
    part_diff.py             # Diff of a part against the version the user last saw (stored mesh); --accept also marks it
    fit_gauge.py             # Small print of one fit interface, cut from the finished part (`cut`), and which ones are worth it (`suggest`)
    preview.py               # CadQuery tessellation + z-buffered preview renderer
    zbuffer.py               # numpy z-buffer rasterizer + orthographic camera (no OpenGL)
    render_preview.py        # Subprocess entry point for preview.py
    section_select.py        # Picks axis-aligned section planes through bore/boss axes (render_preview --auto-sections; standalone CLI)
    export_design_stl.py     # Runs a part script; returns the designed-pose mesh + per-stage feature records in memory (no files, no CLI)
    render_labeled.py        # Five-view name-labeled reference PNG from the in-memory mesh + features (colour labels, leader lines, legend); build.py writes preview/<id>_preview_labeled.png
    feature_frame.py         # Derives a named feature's bbox, axis-snapped normal and depth from the built solid (render_preview --feature; library only)
    mesh_io.py               # Trimesh loader + watertightness validation; lateral_area() feeds toolpath_speed.py;
                             # fold_metrics() finds fin/knife-edge folds for quality_gate's sliver_fin
    build_plan_schema.json   # JSON Schema draft-7 for BUILD_PLAN.json
    printer_profile_schema.json  # JSON Schema draft-7 for profile.json
    profile.default.json # Default profile.json seeded into a fresh directory
    skill_config.default.json # Default skill_config.json (models per LLM role) seeded into a fresh directory

    blocks/
      __init__.py            # Re-exports all blocks
      part.py                # Part step recorder: select/resize/place over plan instances, probes, finishing edges
      primitives.py          # Step primitives (box, cylinder, cone, sphere, prism, revolve, torus); fillet_box, hollow_box
      fasteners.py           # screw_boss, pcb_standoff, snap hooks, alignment pins
      connectors.py          # port_cutout, cable_slot, vent_grid
      hardware.py            # cq_warehouse-backed fastener geometry
      joints.py              # dovetail_groove / dovetail_tongue sliding joints
      gridfinity.py          # Gridfinity bins, baseplates, feet, socket cutters (42 mm grid standard)
      supports.py            # breakaway_fin / place_fin designed-in support fins (reference/support_fins.md)
      imported.py            # import_solid: grader-criterion STEP/BREP import with staged ShapeFix heal
      inventory.json         # Machine-readable block descriptors
      inventory_schema.json  # JSON Schema for inventory.json
      validate.py            # Inventory loader + validator

    exporters/
      __init__.py            # run_exporters(script, formats, output_dir)
      stl.py step.py threemf.py obj.py iges.py scad.py
      threemf_multi.py       # Multi-object 3MF writer + validate_3mf (named unions, multi-body objects, plate + extruder metadata, Core/Production/Materials rules)

  documentation/watch_related.py # Weekly: gh-based check of the related_projects.md Projects (Medium+) -> related_digest.md; new candidates -> related_candidates.md

  evals/
    cases/<case>/        # request.md, golden BUILD_PLAN.json, golden/*.stl, case.json
    run_evals.py         # Scorecard runner (score-only by default; --generate opt-in; --tags filter)
    generate_goldens.py  # Regenerates the golden STLs
    audit_eval.py        # Auditor eval: seeded L-bracket defects; --run MODEL (opt-in) scores the verdict
    import_external_corpus.py # Manual: imports a filtered/sampled slice of a local external
                          # text->CadQuery corpus snapshot into evals/cases/
    cadprompt_bench.py   # External benchmark: delivers cadprompt/parts/*.py, scores vs local CADPrompt
    cadprompt/           # parts/p<id>.py (one script per selected prompt), sample_run.md
    cadgenbench_run.py   # CADGenBench: fetch fixtures, generate output.step, sanity-check, zip
    cadgenbench_proxy.py # CADGenBench: local score vs best published candidates as proxy GT
    README.md            # Eval-runner contract (scoring, cost sources, --generate)

  prompts/
    research.md          # Research agent prompt (dimension lookup table)
    oracle.md            # Oracle agent prompt (acceptance statements from the intent, no plan)
    planning.md          # Planner agent prompt (outputs BUILD_PLAN.json)
    builder.md           # Builder agent operating instructions + return contract
    part.md              # Per-part specification appended to builder.md
    audit.md             # Fresh-context implementation auditor prompt

  templates/
    archetypes.json         # Machine-readable archetype index (name, file, use, params)
    archetypes_schema.json  # JSON Schema for archetypes.json
    enclosure_body.py, lid_sliding.py, lid_snap.py, lid_screwed.py,
    adapter_ring_flanged.py, l_bracket_gusset.py, plate_boss_pattern.py,
    hook.py, clip.py, stand.py,
    gridfinity_bin.py, gridfinity_baseplate.py   # Known-good, pre-verified whole-part templates,
                                    # one per archetype (builder start points)

  skill/                 # Per-phase SKILL.md detail (phase0-4, resume), read on demand
  reference/             # Injected design references (CadQuery patterns, FDM DFM, hardware_dims, Block_Sources)
  openspec/              # OpenSpec specs and change history

  tests/
    conftest.py                      # Adds src/ to sys.path; CadQuery fixtures
    test_blocks.py                   # Block geometry (CadQuery)
    test_run_wrapper.py              # run_cadquery_model.py JSON contract
    test_exporters.py                # Modular exporters (CadQuery)
    test_preview.py                  # preview.py / render_preview.py
    test_mesh_io.py                  # Trimesh loader
    test_stl_to_3mf.py               # 3MF export path
    test_3mf_conformance.py          # 3MF package/mesh/placement/UUID/material rules
    test_cq_warehouse_integration.py # cq_warehouse fastener integration
    test_prose_layer.py              # Paths + CLI flags in SKILL.md/commands/skill/prompts exist -- fast, no CadQuery
    test_plan_params.py              # Expression evaluator: resolve, unknown name, unsafe syntax, change detection
    test_concept_sketch.py           # Concept sketch renderer
    test_agents.py                   # Agent frontmatter, minimal tools, no general-purpose spawns
    test_plan.py                     # Schema validation, Phase 2 summary rendering, parameter
                                     # round-trip -- fast, no CadQuery
    test_pipeline.py                 # State machine: validity order, stale parts, routes, sourcing status -- fast, no CadQuery
    test_freshness.py                # Provenance stamp hash/compare/manifest -- fast, no CadQuery
    test_sbom.py                     # documentation/SBOM.md vs pyproject deps + section-2 paths -- fast, no CadQuery
    test_script_lint.py              # AST pre-flight lint findings + CLI -- fast, no CadQuery
    test_script_history.py           # Script history recording, restore targets, marks -- fast, no CadQuery
    test_part_diff.py                # part_diff.py: baseline, stages, accept mark, failure paths, plan-only change
    test_fit_gauge.py                # fit_gauge.py: poses, refusals, CLI JSON, suggestions
    test_script_ops.py               # Group layout, commands, preflight refusals, unmanaged edits -- fast, no CadQuery
    test_token_budget.py             # Estimate, caps, shed order, progressive injection, report -- fast, no CadQuery
    test_render_prompt.py            # Builder/audit/planning/research prompt rendering -- fast, no CadQuery
    test_skill_version.py            # Version stamping/detection/compare -- fast, no CadQuery
    test_install_check.py            # Duplicate plugin + standalone install detection -- fast, no CadQuery
    test_oracle.py                   # acceptance.json validate/check/verify/rounds -- fast, no CadQuery
    test_quality_gate_oracle.py      # Gate oracle stage on a built body (CadQuery)
    test_log.py                      # Journal/attempt/request_log helpers + CLI -- fast, no CadQuery
    test_regen_prompt.py             # Regeneration-prompt rendering + CLI -- fast, no CadQuery
    test_run_evals.py                # Eval runner scoring path -- fast, no CadQuery
    test_cadprompt_bench.py          # CADPrompt scoring (normalize/ICP/Chamfer/IoU) -- no CadQuery
    test_cadgenbench_proxy.py        # CADGenBench proxy-GT pick + zip member lookup
    test_cadgenbench_run.py          # CADGenBench prompts, canonical pose + zip packaging (CadQuery)
    test_edit_command.py             # /cq-design:edit import -> diff -> STEP sequence, frame kept (CadQuery)
    test_import_solid.py             # import_solid staged heal + wrapper invalid_brep/step_unrepairable (CadQuery)
    test_import_external_corpus.py   # External-corpus importer filter/sampling/golden gen (CadQuery)
    test_eval_corpus.py              # Corpus sanity: plans validate, goldens match dims
    test_printer_profile_validate.py # profile.json schema + write-back -- fast, no CadQuery
    test_orca_profile.py             # Orca preset discovery, inheritance, field mapping, process selection, staleness (fixtures/orca/) -- fast, no CadQuery
    test_edge_treatment_check.py     # Chamfer/fillet rule check (CadQuery)
    test_toolpath_speed.py           # Corner/crowding print-time advisor (CadQuery)
    test_supports_block.py           # breakaway_fin / place_fin geometry (CadQuery)
    test_fin_placement.py           # fin_placement suggestions + gate fin_hint / sacrificial handling (CadQuery)
    test_gridfinity.py               # Gridfinity blocks + conformance check (CadQuery)
    test_minimal_cutout_search.py    # Parameter bisection search against a kinematics entry (CadQuery)
    test_sliver_fin.py               # Fin detection on a real part (fixtures/rim_fillet_fins.py.txt) with four zero-thickness fins (CadQuery)
    test_templates.py                # Archetype index validation + per-template lint/geometry/pre-conversion volume
    test_step_part.py                # Probes, registry, plan probes, Part steps, finishing edges (CadQuery)
    test_interface_area.py           # interface_area on cone/cube, slivers, column, through-pin (CadQuery)
    test_inventory_probes.py         # Every inventory entry's probes pass on its default build (CadQuery)
    test_step_worker.py              # Step worker cache, reports, snapshots, stuck rule, warm/fallback (CadQuery)
    test_pose_terminology.py         # Retired frame-term guard -- fast, no CadQuery
    test_process_hygiene.py          # Repo hygiene: every test reached, no retries/bare skips, src/ scripts registered -- fast, no CadQuery
    test_prompt_examples.py          # Prompt fenced examples validate/run; reference/ paths resolve (CadQuery)
    fixtures/
      orca/                          # Trimmed Snapmaker_Orca data dir (system + user presets, .conf) for test_orca_profile.py
```
