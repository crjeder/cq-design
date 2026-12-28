# Related projects

Projects surveyed for ideas relevant to this skill. Task tracking in github issues. Closed issues result in an "done" in the reating column. every other open idea is
marked **Open** in the table below, with background in [Details](#details).

**Rating** = how much the project is worth to this skill: `High` (directly adoptable or
already shaped the pipeline), `Medium-High`, `Medium` (a concrete transferable idea),
`Low-Medium`, `Low` (little to take), `None` (not applicable).

## Watchlist

Run weekly: `python documentation/watch_related.py [days]` (needs `gh`). It writes
[related_digest.md](related_digest.md) (new commits/releases since the last run for every Projects row
rated Medium or better) and [related_candidates.md](related_candidates.md) (new code-CAD / 3D-printing
+ AI repos, heuristically rated; Medium or better are appended to the Projects table below).

## Projects

| Project | What it is | Rating | Ideas worth adapting / status |
|---------|-----------|--------|-------------------------|
| [RawMechatronicsOrg/joint-maker](https://github.com/RawMechatronicsOrg/generative-design-lab/tree/main/joint-maker) | Joint maker (23 stars, MIT, Python / Qt / VTK / torch): grows the joint between two beams by voxel topology optimisation (BESO) and exports STL | Low-Medium | Read the README and `printing.py`: ranks 700 print directions by inter-layer pull against support volume and offers strongest / fewest supports / compromise. `fem_check.py` already scores orientations from one solve; the only extra is showing the strength-against-support trade-off, which belongs with [#382](https://github.com/crjeder/cq-design/issues/382). Voxel results are not parametric CAD |
| [KreziFeniksGit/kern](https://github.com/KreziFeniksGit/kern) | B-rep kernel (1 star, LGPL-2.1, Rust, Windows only, v0.1.1) ported from OCCT with AI help; JSON recipes in, STEP / STL out, MCP server | Low-Medium | Read the README: `inspect` reports face provenance after a boolean (which tool kept how many faces) and a rule file checks holes, distances and minimum wall. `measure_brep.py`, `verify_boolean` and `fillet_probe` cover the same ground on the real OCCT. Nothing to adopt |
| [open3dbuilds/open3dbuilds](https://github.com/open3dbuilds/open3dbuilds) | Browser CAD workbench (40 stars, MIT, TypeScript) on Replicad + Manifold with an AI agent, MuJoCo physics and 28 printer profiles; the user pins a spot on the model to ask for an edit | Medium | Read the README and `src/lib/ai/pin-context.ts`: a pin reaches the model as part id, point in mm, outward normal and the instruction to change only the features there. Good reference format for pointing in the viewer. **Open:** [#474](https://github.com/crjeder/cq-design/issues/474) |
| [outprinted/outprinted](https://github.com/outprinted/outprinted) | Agent-written build123d parts (11 stars, AGPL-3.0, TypeScript + Python) with sliders from source comments, a caliper sheet and OrcaSlicer slicing | Low-Medium | Read the README, `opcache.py` and `errors.py`: a content-hash cache of kernel operations and plain-language build failures. `step_worker` prefix caching and typed errors already do this. AGPL, so ideas only |
| [demirsrmli/engineerr](https://github.com/demirsrmli/engineerr) | Claude Code skill plus CadQuery scripts (1 star, MIT) for precision parts | Medium | Read the README and `scripts/fit.py`: a bore ladder plus pin with a CSV that lists diametral and per-side gap separately, the usual source of a factor-two clearance error. **Open:** fit gauge [#506](https://github.com/crjeder/cq-design/issues/506); printer calibration [#329](https://github.com/crjeder/cq-design/issues/329) |
| [nirholas/photo-to-printable-part](https://github.com/nirholas/photo-to-printable-part) | Photos plus one known size to a parametric build123d part (1 star, MIT, xAI models) | Medium | Read the README and `fit.py`: projects model edges into the photo and solves camera and named sizes by rebuilding; sizes that move no visible edge are marked assumed. Its own figures for 8 objects: mean size error 7.9 % before and 5.7 % after the fit, worst size 107.5 %, 11-35 min per part. Too coarse for fits; the assumed marking is the useful part. Reference for [#402](https://github.com/crjeder/cq-design/issues/402) |
| [AndreasZachariae/ai-cad-3Dprint-workspace](https://github.com/AndreasZachariae/ai-cad-3Dprint-workspace) | Claude Code workspace for build123d parts (1 star, MIT); measures a flat part from a photo on an A4 / Letter sheet or a scan | Medium-High | Read the README and `cadlib/contour.py`, `photo.py`, `curves.py`: sheet corners give the scale, shadows are left out, part height is corrected, and the outline is fitted with lines and arcs. Best idea of this batch, because Phase 1 stores images but measures nothing. Accuracy (0.3-0.5 mm) is asserted on synthetic images only, and it needs opencv + shapely. **Open:** [#507](https://github.com/crjeder/cq-design/issues/507), first step for [#402](https://github.com/crjeder/cq-design/issues/402) |
| [afterlight-engineering/open-maker](https://github.com/afterlight-engineering/open-maker) | Local alternative to 3D Builds (230 stars, AGPL-3.0, Python): short ask / draw / look / check loop on your own machine | Low | Read the README and `checks.py`: a smaller version of the loop and checks this pipeline already has. AGPL. Nothing to adopt |
| [TechnikWeber/Genstrio](https://github.com/TechnikWeber/Genstrio) | Browser generators (3 stars, AGPL-3.0, TypeScript) for enclosures, adapters, drawer organisers and Gridfinity | Low-Medium | Read the README: enclosure templates for Pi, Arduino and ESP32 boards with standoffs and connector openings. Useful as a feature list for [#380](https://github.com/crjeder/cq-design/issues/380); AGPL, so no code or data copying |
| [sanchousf/ai-toolkit](https://github.com/sanchousf/ai-toolkit) | Agent tools (2 stars, MIT, Python) including a 3D viewer with a scratchpad: coloured strokes on the model are read back by the agent as mm coordinates | Low-Medium | Read the README: `cad-bridge drawings --json` is a second reference for pointing in the viewer, by stroke in place of pin. **Open:** [#474](https://github.com/crjeder/cq-design/issues/474) |
| [Rheosoph/scultfree](https://github.com/Rheosoph/scultfree) | Own script language and kernel (1 star, MIT, Rust) for watertight solids with layered textures | Low | Read the README: STEP import becomes a mesh, so the B-rep checks here would not apply. Nothing transferable to CadQuery |
| [OneNoted/blood-rivet](https://github.com/OneNoted/blood-rivet) | CAD in the Blood language (1 star, no licence), 2.5D extrusions only, with motors and motion checks | Low-Medium | Read the README: `rivet gauge` checks the smallest gap between two named pieces over a motor's range and reports the closest points. `kinematic_check.py` measures that gap but drops it when nothing collides. No licence, idea only. **Open:** [#509](https://github.com/crjeder/cq-design/issues/509) |
| [Juwan-Hwang/jkit](https://github.com/Juwan-Hwang/jkit) | CadQuery jewellery kit (0 stars, all rights reserved) with a gate built from source-cited manufacturing rules | Medium | Read the README, `rules/gate.json` and `gate.py`: every threshold carries its source URL, the file is hash-locked so an agent fixes the design and not the limit, and `not_evaluated` counts as a failure. Fits [#337](https://github.com/crjeder/cq-design/issues/337), [#339](https://github.com/crjeder/cq-design/issues/339), [#332](https://github.com/crjeder/cq-design/issues/332). Its outward gap rays are a way to check narrow openings without shapely ([#508](https://github.com/crjeder/cq-design/issues/508)). Ideas only, no code |
| [vadimivanenko/revcad](https://github.com/vadimivanenko/revcad) | Photo to parametric build123d part (0 stars, MIT, macOS app + CLI) from 6 templates, scaled by a coin or card | Low | Read the README: states 5-10 % scale error from the reference object. Its sourced dimension table is covered by `hardware_dims` and the research agent |
| [artemka121212/bambu_p1s](https://github.com/artemka121212/bambu_p1s) | build123d toolkit for the Bambu P1S (0 stars, MIT): mesh healing, printability checks, coupons, photo rectification | Medium | Read the README and `assembly_core.py`, `reverse_engineer.py`, `dfm_validator.py`: `create_fit_check_coupon` intersects the finished part with a small box, so the coupon cannot differ from the part. **Open:** [#506](https://github.com/crjeder/cq-design/issues/506). G-code post-processing is out of scope |
| [tropoklad/lepka-cad](https://github.com/tropoklad/lepka-cad) | Text to 3D model with STL, 3MF and STEP output (0 stars, MIT, Replicad JavaScript) | Low | Read the README and `explain.js`: maps kernel exceptions to call, line and hint. Typed errors and `fillet_probe` already do this |
| [alphadl/mesh-repair-mcp](https://github.com/alphadl/mesh-repair-mcp) | MCP server (232 stars, MIT) that repairs meshes on a copy, reopens the saved file and checks bores and tolerances against a drawing contract | Low-Medium | Read the README: finds a missing, shifted or undersized hole in a watertight STL, but only bores along Z on flat plates. This pipeline measures the B-rep and validates the 3MF on write. Relevant if mesh input arrives: [#389](https://github.com/crjeder/cq-design/issues/389) |
| [LiUAutomationLab/LOOM](https://github.com/LiUAutomationLab/LOOM) | Text-based CAD language (10 stars, Apache-2.0) in Modelica style on OCC, with assemblies | Low-Medium | Read the README: a new language, so nothing to reuse. One data point: a local model solved 19 of 24 tasks with step-by-step guidance and 9 of 24 alone, which supports the step scripts here |
| [evnchn-agentic/agentic-3d-modeling](https://github.com/evnchn-agentic/agentic-3d-modeling) | One SKILL.md (4 stars, MIT) with lessons from agent-driven modelling: verify loop, OCC gotchas, snap-fits | Medium | Read the skill: warns of checks that repeat the model's own assumption, gives a wrap-angle formula for snap-in cradles, and flags large flat bases for warping. The first is handled by the separate oracle agent; the warping limits rest on one failed print, so no issue. The cradle formula is worth reusing if a snap cradle block is ever added |
| [ciotorcristian/3d-print-editor](https://github.com/ciotorcristian/3d-print-editor) | FreeCAD skill (1 star, MIT) for editing printable parts with a 6-view check sheet | Low-Medium | Read the README and `inspect_model.py`: bed contact drawn green, fillet radius back-off and a diagonal bed-fit test. Back-off is covered by `fillet_probe` and diagonal fit by `build_volume_metrics` (tried with a 300 mm bar on a 256 mm bed). Only the green bed contact in previews is new, and it is cosmetic |
| [ahmedhosam283843/text-to-cad-agent](https://github.com/ahmedhosam283843/text-to-cad-agent) | CadQuery agent on a local LLM (0 stars, no licence) with checks derived from the spec | Low-Medium | Read the README: reports its own limits, 7 of 15 tasks passed and 3 on the first try. Rebuilds with a parameter changed by 1 mm to prove it is live ([#353](https://github.com/crjeder/cq-design/issues/353)) and hints at radius / diameter mix-ups when a hole is half size. No licence, ideas only |
| [panzer199696-eng/ai-3d-print-kit](https://github.com/panzer199696-eng/ai-3d-print-kit) | Russian-language kit (0 stars, MIT, build123d) for AI-made printable parts with worked examples | Low-Medium | Read the README and the Geneva drive example: asserts a minimum clearance over a full turn in 0.25 degree steps. **Open:** [#509](https://github.com/crjeder/cq-design/issues/509) |
| [al4xdev/3d-print-studio](https://github.com/al4xdev/3d-print-studio) | build123d workspace (0 stars, MIT) with two gates; the second is a real OrcaSlicer slice | Low | Read the README: the slice yields time and filament. Already tracked in [#387](https://github.com/crjeder/cq-design/issues/387), [#437](https://github.com/crjeder/cq-design/issues/437) |
| [measuredtwice-3d/printcad](https://github.com/measuredtwice-3d/printcad) | build123d / OpenSCAD toolkit (0 stars, MIT) whose checks each come from a failed print | Medium-High | Read the README, `inspect_mesh.py` and `gauge_rules.py`: the richest check set of this batch. A slot narrower than the nozzle prints closed, and a test on a 0.25 mm slit gave no finding from this project's printability check. It also asks for a gauge before a large part with fits. **Open:** [#508](https://github.com/crjeder/cq-design/issues/508), [#506](https://github.com/crjeder/cq-design/issues/506). Its insertion check (does the object fit at every depth) overlaps [#371](https://github.com/crjeder/cq-design/issues/371) |
| [ashishexee/chamfer-ai](https://github.com/ashishexee/chamfer-ai) | Web app (0 stars, no licence file) that turns a part description into CadQuery, runs it in a locked-down Docker sandbox, inspects the B-rep (validity, volume, bbox, counts), renders multi-angle previews, and repairs failures from a classified error plus hint; parametric sliders, STEP / STL / GLB export, versioned iterations | Low-Medium | Read the README: the same generate / run / inspect / render / repair loop this pipeline already has (`run_cadquery_model.py` typed errors, previews). Only extras: asking clarifying questions when a prompt lacks dimensions (covered by Phase 1) and exposing parameters as live sliders; no code worth adopting |
| [wilsonchenghy/prometheus-cad-harness](https://github.com/wilsonchenghy/prometheus-cad-harness) | Claude Code harness (5 stars, Apache-2.0, Python) where the agent writes a build123d program and the harness checks it: collisions / floating parts, joint motion range, motor torque, FEA, bolt reach, printability / machinability; browser viewer where the user draws feedback on the model; exports drawings, BOM, STEP, MuJoCo | Medium | Read the README: closest match to this pipeline's shape. Transferable ideas: parts declare joints, loads and bolts in the program so checks run from declarations (cf. `interfaces` in the plan), a bolt-reach check, and draw-on-model feedback at the checkpoint. Motion, FEA and robotics catalogue are out of scope; build123d, not CadQuery |
| [theosib/print3d-fonts](https://github.com/theosib/print3d-fonts) | 16 font families (144 TTFs, 9 variants each, 9 stars) tuned for FDM: stroke and counter widths reach the 0.4 mm nozzle limit, every glyph verified as a valid FreeCAD solid and sliced in OrcaSlicer at 3.5-10 mm cap height; Outline and Background variants for multi-colour plaques | Low-Medium | Read the README: a drop-in font set for embossed / engraved labels via CadQuery `text(fontPath=...)`; the minimum cap height per nozzle is a usable text-feature printability rule. Licence is `Other`: check before bundling. Not a pipeline change, only a label-text recommendation |
| https://github.com/pfrankov/slicer-copilot | Node CLI (OpenAI-compatible LLM) that reads a Bambu Studio `.3mf` and tunes process settings for a goal (strength / speed / visual quality) with an explanation per change; never touches geometry; `--dry-run`, non-interactive mode | None | Read the README: slicer-setting tuning on finished projects, past this skill's delivery boundary; `sync_profile.py` covers the Orca presets |
| https://github.com/mateustoin/3DReport | Local-first open-source quoting / order tracker for 3D-print sellers: drop a G-code, get real cost, send a quote by WhatsApp or PDF; 1 star | None | Read the repo description: print-shop business tooling, past this skill's delivery boundary; nothing for part design |
| https://github.com/youttiao/agent-3d-lab | Chinese-language knowledge base + workflow + case library for coding agents doing 3D (STEP, URDF, MuJoCo); worked example reverse-engineers a Robotiq gripper finger; 0 stars | Low-Medium | Read the README: mostly notes on another text-to-CAD toolchain. Only data point worth a look is its docs/08 census of 2307 AI-generated 3D assets (slicable rate, licence traps, mesh -> CAD comparison), relevant to the mesh-input route; no code to adopt |
| https://github.com/anthonydaros/fatia-mcp | GPL-2.0 fork of a TypeScript MCP server preparing STL / 3MF for Bambu Studio: analyze model and settings, slice locally, compare configs or printers, calibration projects, optional Blender mesh edits; GUI-only printing, no printer connection | Low | Read the README: slicer-side preparation of finished meshes, which `build.py` / `sync_profile.py` already cover from the Orca presets; GPL rules out copying code. The printer-comparison idea (same part sliced for several printers) is the only part with a design-time angle |
| https://github.com/youttiao/agent-3d-lab | Duplicate of the agent-3d-lab row above | None | Duplicate row; see the first entry |
| [OrkiCAD](https://github.com/jlopfri921/OrkiCAD) | Apache-2.0 local-first CAD studio (version 0.0.1 prototype): Ollama / ComfyUI assistance over OpenSCAD and FreeCAD with editable parameters; 0 stars | Low | Read the README: self-described prototype with no tagged release; parameter review before generation is the idea `plan` approval already covers |
| https://github.com/aje35/print3d-skill | Python library packaged as an agent skill (create via OpenSCAD, mesh analysis + 6-strategy repair, boolean / scale / split modify, G-code validate, failed-print diagnosis); six features marked complete, 0 stars, last push 2026-03, no licence listed | Low-Medium | Read the README: broad but shallow, and it works on meshes rather than a parametric source. The diagnosis module (defect category + printer + material -> ranked setting changes) and `query_knowledge(mode, material)` lookup are the only parts with a pattern to borrow, both past the delivery boundary like Obico |
| https://github.com/builtbyd3v/Albie | Hackathon mixed-reality engineering desk on Meta Quest 3 with a voice agent; build123d part rebuilds by voice while a RocketPy flight simulation updates; 5 stars | Low | Read the README: demo-grade; the one echo is re-running a physics check on every parameter change, which `fem_check.py` already does for the load case |
| https://grandpacad.com/en | Closed hosted AI modeller (text / image -> model with exact millimetres, "CAD for 3D printing") plus free mesh repair / scale / split / orientation / weight tools | Low | Description only: no source or contract visible; its browser mesh tools duplicate `print_orientation.py` and the quality gate |
| https://github.com/KHAEntertainment/scadforge | Local-first Claude-agent workspace generating OpenSCAD: render views, mesh checks (manifold, volume, bbox), Customizer parameter editing with a WASM preview, project snapshots; early development, 0 stars | Low-Medium | Read the README: closest to this pipeline's loop but on OpenSCAD with Docker-pinned renders. Server render authoritative over browser preview, and snapshot history per project are the transferable bits; MCP package is a placeholder |
| https://github.com/ModelRift/openscad-skill https://modelrift.com/ | Agent skill for OpenSCAD: render-inspect-revise loop, versioned `out.vNN.stl` outputs, cross-section tools, STL revision diff images, compact reference parts (threaded connector, hinges); 35 stars, active | Medium | Read the README: the same visual-QA loop; its stated lesson (a clean isometric hides defects that sections and measurement expose) supports `preview.py --cross-sections`. Borrowable: fit-coupon-first rule for threads and a bundled reference-part set for mechanisms; revision diff images between attempts echo cadgate's differential comparison |
| [thereprocase/cad-skill](https://github.com/thereprocase/cad-skill) | Claude Code CadQuery skill with a phased checkpoint pipeline and DFM checks | done | Dimensioned cross-section rendering at critical features -> `preview.py`'s `--cross-sections`; `cq_debug_helpers.py` catching silent boolean failures / workplane drift -> `cq_verify.py`'s `verify_boolean`/`check_workplane`; dual-layer (construction-time + post-export) validation -> `cq_verify.py` + `quality_gate.py` |
| [vericontext/cadgate](https://github.com/vericontext/cadgate) | Quality gate / PR reviewer for AI-generated CadQuery / build123d | Medium-High | Differential geometry comparison (volume / bbox / wall-thickness delta vs the previous attempt) -- `quality_gate.py` judges each attempt in isolation and has no notion of a baseline, so a regression between attempts is invisible today; per-class exit codes for CI gating. LLM-judge intent match is only partly covered by the implementation audit -- the auditor judges the render against `BUILD_PLAN.json`, never against `request_log`, so a plan that misread the request passes the bar (see `intent_recognition.md`) **Open:** differential geometry stage = TODO Top 10 #7; optional-external LLM intent-match ([details](#cadgate-style-gate-checks)). |
| [jmwright/cadquery-llm-skill](https://github.com/jmwright/cadquery-llm-skill) | Maintainer-authored skill teaching LLMs idiomatic CadQuery | done | Anti-patterns integrated as `reference/CadQuery Anti-Patterns.md` (kernel / stateful-context / API-mechanic tiers) + fluent recipes folded into the pattern reference (change `add-cadquery-anti-patterns`); Free Function API content excluded (pipeline is fluent-only) |
| [ChristophSchranz/Tweaker-3](https://github.com/ChristophSchranz/Tweaker-3) | Auto-rotation optimizer for 3D print orientation | done | All three ideas landed in `print_orientation.py`: progressive overhang penalty (severity exponent), area-cumulation candidate generation (`_area_cumulation_normals`), build-height minimization (the `min_build_height` optimize mode) |
| [Text-to-CadQuery (arXiv 2505.06507 + code)](https://github.com/Text-to-CadQuery) | Research generating CadQuery code directly (not command sequences); ~170k text->CadQuery pairs, finetuned 124M-7B models | High | Chamfer distance as mesh-vs-reference regression metric -> `evals/run_evals.py`'s `chamfer_mm`; render-then-judge eval -> the part loop's visual review + implementation audit; the direct-codegen-over-B-rep-command-sequences finding validates this skill's design retrospectively (nothing left to adopt) **Open:** metric - executability / syntax pass rate on attempt 1 = [#430](https://github.com/crjeder/cq-design/issues/430). |
| [cyberchitta/cad-khana](https://github.com/cyberchitta/cad-khana) | build123d CLI / agent skill with a diagnostics-first (not vision-first) loop | Medium-High | Assertions-as-constraints -> `cq_verify.py`; `diagnostics.json` of interferences / clearances / wall thickness / overhangs -> `quality_gate.py`'s structured report + the kinematic/clearance/keep-out stages. Still open: HLR line-art drawings for shape questions renders can't answer -- `preview.py` renders orthographic *tessellation*, not hidden-line-removal edges **Open:** design-rule-file / assertions = TODO Top 10 #9 ([details](#diagnostics-as-assertions)). |
| [jacksonferrigno/cad-llm](https://github.com/jacksonferrigno/cad-llm) | Local desktop app: NL -> CadQuery code -> 3D preview / STEP, Qwen 4B via MLX, sandbox-and-self-correct loop | Low | Exploratory-vs-build prompt routing and the sandbox-execute-read-error-retry loop are what Phase 2 -> the part loop already do; only the on-device-model option is unadopted, and it conflicts with the Claude-5 routing in `CLAUDE5_CONVERSION_PLAN.md` |
| [outerreaches/talkcad](https://github.com/outerreaches/talkcad) | Conversational OpenSCAD Electron app with orchestrator/builder/researcher agents | Medium | Spec tracking with explicit/inferred/default values plus per-spec verification status; web research for real-world dimensions; vision-based verification of rendered models |
| [Rahix/FusedFilamentDesign](https://github.com/Rahix/FusedFilamentDesign) | FreeCAD PartDesign addon of parametric FDM design-for-printing features | Medium-High | Teardrop horizontal holes -> `blocks/connectors.py`'s `teardrop_bore`/`teardrop_post`; counterbore for overhang-free holes -> `blocks/fasteners.py`'s `counterbore_hole`; vertical-edge fillet rule -> enforced (advisory) by `edge_treatment_check.py`. Still open: thread-forming ribs, zip-tie channels -- neither exists in `blocks/inventory.json` |
| [partcad/partcad](https://github.com/partcad/partcad) | Package manager for hardware / manufacturable products across CAD kernels (CadQuery, build123d, OpenSCAD), YAML assembly format, BOM, AI-assisted workflows | Low-Medium | Package-manager framing for reusable, versioned part definitions with declared metadata (parallels `blocks/inventory.json`); YAML assembly format tracking BOM and part relationships across CAD kernels; caching rendered models to speed iteration **Open:** adoption strategy not evaluated (reimplement / pinned dep / reference) ([details](#partcad)). |
| [r3c0nshade/CADForge](https://github.com/r3c0nshade/CADForge) | Prompt-to-CAD web app: multi-provider LLM (Claude / GPT / GLM / NVIDIA / Ollama) writes CadQuery, sandboxed execution, Three.js preview, STEP/STL/OBJ/DXF export | Low-Medium | Still open: per-part version history across iterative edits (`build/attempts.jsonl` records attempts but keeps no script snapshots). Provider-agnostic backend is out of scope for a Claude Code skill |
| [w1ne/kernelCAD-web](https://github.com/w1ne/kernelCAD-web) | Agent-native CAD: design brief -> editable `.kcad.ts` -> evaluated model -> deterministic validation (OpenCASCADE via Replicad) | Low-Medium | "Editable source is truth" and deterministic-validation-before-visual are already the pipeline (`script_lint` -> wrapper -> gate, then review). Still open: importing vendor STEP geometry for real hardware instead of parametric primitives -- see the B-Rep Part Libraries table below, which `blocks/hardware.py` does not yet draw on |
| [pzfreo/build123d-mcp](https://github.com/pzfreo/build123d-mcp) | MCP server letting an assistant build a build123d part incrementally with render/measure/validate after every step ("eyes for the AI") | Low-Medium | The reported CADGenBench jump (36%->46%) from per-step visual+measured feedback validates this skill's existing render+validate loop but adds nothing to adopt; the `install_skill` workflow-order scaffold is the prescriptive pattern de-emphasized post-C2 |
| [pzfreo/augura](https://github.com/pzfreo/augura) | Pre-alpha (0.1.x) build123d BREP printability analyser: overhangs/bridges, axis-pose orientation ranking, tip-over, bed-fit, brim risk, min vertical feature, wall thickness; emits an estampo.toml fragment; Apache-2.0 | Medium | Mostly already covered, often better (bridges, orientation, tip-over, thin walls). Ported: brim/lift-risk advisory, sub-layer vertical step vs `layer_height_mm`, per-part `enable_support`/`brim_type` in the estampo export ([crjeder/cq-design#255](https://github.com/crjeder/cq-design/pull/255)). **Open:** bed-fit vs build volume (needs bed dims in `profile.json`) -- [details](#augura-printability-checks) |
| [CadQuery/cadquery-contrib mcp-server](https://github.com/CadQuery/cadquery-contrib/tree/master/mcp-server) | Official CadQuery MCP server (render / inspect / get_parameters / export) | Medium | `get_parameters` style extraction of customizable script params for a parametric re-run UX (this skill avoids MCP by design) **Open:** `get_parameters` - extract customizable params from a script for parametric re-runs ([details](#get_parameters)). |
| [mikekuniavsky/mcp-cadquery-server-public](https://github.com/mikekuniavsky/mcp-cadquery-server-public) | MCP server executing CadQuery in sandboxed subprocesses, exporting 3MF/PNG/GLB via cloud storage | Medium | AST-based allowlist validation before executing generated code (safer than bare `exec`); export-format selection by result type (`cq.Assembly` -> GLB for per-part color, `cq.Workplane` -> 3MF), parallel to this skill's `dict[str, Workplane]` union-splitting |
| [Kevoyuan/AgentSCAD](https://github.com/Kevoyuan/AgentSCAD) | NL -> validated OpenSCAD artifacts, cost-conscious progressive pipeline (generate once, validate deterministically, repair only on failure) | Medium | Repair-only-on-failure -> `quality_gate.py` defaults `allow_fix=False` (IMPROVEMENT_PLAN item 10); parsing assignments into editable parameters -> `import_params.py`'s `PARAMETERS` reconciliation |
| [deGravity/aidl](https://github.com/deGravity/aidl) | Research DSL (AI Design Language) standardizing CAD construction into a hierarchical Structure/Geometry/Constraint tree for more reliable LLM generation | Low | Semantic dot-notation auto-naming of every generated entity for clearer error feedback; designing for iterative *appending* to a construction tree rather than editing existing statements, relevant if `part.md` prompts move toward incremental edits |
| [Hiram31/CADialogue](https://github.com/Hiram31/CADialogue) | Research: multimodal (text/voice/image) conversational assistant driving FreeCAD via generated Python macros | Low-Medium | Macro caching with vector-similarity retrieval of previously-confirmed designs (reported 85x speedup vs regenerating from scratch) -- a pattern for caching known-good part scripts by description similarity |
| [BenCaunt/SynthCAD](https://github.com/BenCaunt/SynthCAD) | Framework wrapping build123d with CLIs/registries/export tooling, packaged as reusable "skills" for coding agents (Codex etc.) | Low | PR-integrated interactive CAD diff viewer so an agent (or reviewer) can inspect its own geometry changes inline; scoped CI that fans framework changes across sibling projects while containing project-local ones |
| [Svetlana-DAO-LLC/cad-agent](https://github.com/Svetlana-DAO-LLC/cad-agent) | Containerized build123d rendering server: agent sends commands, gets back PNG/STL/STEP/3MF, decides next step | Low-Medium | Technical/blueprint-style 2D dimensioned-drawing renders alongside 3D views, distinct from this skill's multi-view PNG preview |
| [testingacount2026-ui/cadx-local](https://github.com/testingacount2026-ui/cadx-local) | Local Ollama + CadQuery + Flask web app for NL -> CadQuery, no cloud dependency | Low | Auto-computed volume/surface-area/bbox property panel alongside the generated model, echoing `measure_stl.py`'s feature extraction but surfaced directly in the iterate UX |
| [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad) (forks: [cedrickchee](https://github.com/cedrickchee/text-to-cad), [costrict mirror](https://github.com/costrict-plugins-repo/earthtojake-text-to-cad-cad); web wrapper [CodeEagle/text-to-cad-web](https://github.com/CodeEagle/text-to-cad-web)) | build123d agent-skills library (CAD + URDF + G-code + DXF skills) for Claude / Codex | Medium | Skill decomposition into CAD / slicing / URDF / DXF sub-skills; multi-format export pipeline (STEP / 3MF / GLB) beyond STL |
| [rawwerks/VibeCAD](https://github.com/rawwerks/VibeCAD) | build123d skills library plus render-glb and gltf-transform plugins | Medium | IoU / Dice / precision-recall mesh metrics for AI-output regression; `bd_warehouse` fasteners and `gggears` parametric gears (parallel to `blocks/hardware`) **Open:** metric - volumetric IoU / Dice next to `chamfer_mm` via `trimesh.boolean` ([details](#metric-volumetric-iou)). |
| [lwidm/cq_gears](https://github.com/lwidm/cq_gears) | Parametric involute spur/helical gear generator for CadQuery (exact analytical curve equations, no boolean approximation) | Medium | Fills the gap in `blocks/` for gear geometry; upstream declares no license, so it's referenced as a downloadable external resource in `planning_notes` rather than pinned or vendored |
| [lightoshadow/text-to-openscad](https://github.com/lightoshadow/text-to-openscad) | Claude Code plugin: plan -> write `.scad` -> render -> iterate up to N rounds | Low-Medium | Manifold genus / facet stats as a geometry sanity check; color-coded multi-part renders to spot clipping and gaps; standard multi-view grid (iso/top/front/right) |
| [rohittp0/ClaudeCAD](https://github.com/rohittp0/ClaudeCAD) | Claude Code + OpenSCAD plugin, Interview -> Design -> Code -> Validate -> Export | Medium | `admesh` mesh-integrity validation as an export-time gate; explicit interview phase before modeling |
| [levkropp/ClawSCAD](https://github.com/levkropp/ClawSCAD) | Electron app gluing OpenSCAD + Claude Code via an OpenSCAD MCP subprocess | Low-Medium | Checkpoint branching (immutable model tree, revert + branch alternatives); auto error-feedback loop from render failures |
| [Masoudjafaripour/Vibe_CADing](https://github.com/Masoudjafaripour/Vibe_CADing) | Multi-agent generative pipeline: Planner / Retriever / Generator / Critic | Low-Medium | Critic with manufacturability heuristics (symmetry, center-of-mass, structural validity); RAG retrieval of CAD examples to ground generation |
| [OpenOrion/CQAsk](https://github.com/OpenOrion/CQAsk) (fork [alexmao1024/CQAsk-Pro](https://github.com/alexmao1024/CQAsk)) | CadQuery chat web app (React + Python + OpenAI) | Low | Chat-driven iterate UX; validates inline CadQuery codegen with STL/STEP export straight from the UI |
| [ankurhanda/claude-cad](https://github.com/ankurhanda/claude-cad) | build123d models built from image-derived construction prompts | Low | Image -> structured construction-prompt intermediary (vs direct image->CAD); named multi-part assembly modeling (42- and 74-part examples) |
| [fa-mc/vibe-cading](https://github.com/fa-mc/vibe-cading) | AI-friendly parametric CadQuery component library | Medium | Reusable AI-oriented CadQuery component set, a direct parallel to this skill's `blocks/` **Open:** cherry-pick parts as reference when adding blocks, not a dependency ([details](#vibe-cading)). |
| [ConAcademy/WeaselToonCadova](https://github.com/ConAcademy/WeaselToonCadova) | Experiment: Claude generates Cadova (Swift CSG) code from reference images, exports 3MF | Low | Automated visual self-correction loop (render 3MF -> PNG via `f3d`, analyze, fix, re-render); image-reference-driven modeling (Cadova/Swift itself not applicable) |
| [AkBKukU/scad-HirthJoint](https://github.com/AkBKukU/scad-HirthJoint) | Parametric Hirth face-spline coupling in OpenSCAD | Low-Medium | A Hirth coupling block extending `blocks/joints`; quarter-tooth rotation offset so mating halves self-align |
| [raybellis/hingefold](https://github.com/raybellis/hingefold) | Print-in-place latching fold/living-hinge joints for OpenSCAD | Medium | A print-in-place latching fold-hinge block; print-in-place joints are exactly what `kinematic_check` already sweeps without special-casing |
| [CameronBrooks11/panel-cube-joints](https://github.com/CameronBrooks11/panel-cube-joints) | Parametric panel / cube joinery in OpenSCAD (base shell, connectors, cube cluster) | Medium | Parametric panel-connector blocks for box / enclosure assemblies |
| [Rahix/FreeCAD-Macros](https://github.com/Rahix/FreeCAD-Macros) | FreeCAD macros generating parametric FDM geometry (same author as FusedFilamentDesign) | Medium | Overhanging-counterbore and rib-forming-thread generators; a macro that exports parametric part variants |
| [RareSense/Nova3D](https://github.com/RareSense/Nova3D) | Code-native 3D asset gen: text/image -> executable Blender Python -> structured GLB with named parts, assembly tree, joint pivots | Low-Medium | "Program is the source of truth, mesh is the compiled output" principle (matches this skill); exporting named, separately addressable parts plus assembly hierarchy and joint pivots, paralleling the named-object 3MF + `kinematics` design |
| [BaLaurent/ClawdCAD](https://github.com/BaLaurent/ClawdCAD) | Electron app: Claude Agent SDK + OpenSCAD, offline-first, git-native | Low | Dual compile (STL + OFF) to carry per-face color for visual diffing; git-native model history with temporal 3D preview/diff (compare to ClawSCAD's checkpoint branching) |
| [WKJBryan/cadquery-library](https://github.com/WKJBryan/cadquery-library) | CadQuery fine-tuning dataset: 2600+ parametric 3D part examples | High | Large corpus of parametric CadQuery examples usable as few-shot references or golden-mesh regression fixtures (parallels the Text-to-CadQuery dataset) **Open:** [#431](https://github.com/crjeder/cq-design/issues/431). |
| [intuitia/CadQuery-Project](https://github.com/intuitia/CadQuery-Project) | LEGO / CaDA / COBI-compatible building-block part designs in CadQuery | Low-Medium | Reusable, domain-specific parametric block library (LEGO-style connectors), a direct parallel to this skill's `blocks/` |
| [WyNo22/IA2CAD](https://github.com/WyNo22/IA2CAD) | FastAPI + GPT-4o-mini NL-to-CadQuery assistant with clarifying-question wizard and live Three.js/STL preview | Low-Medium | Structured-JSON spec intermediary between NL prompt and CadQuery code; clarifying questions asked before modeling begins (parallels talkcad's spec tracking) |
| [rishigundakaram/cad-query-workspace](https://github.com/rishigundakaram/cad-query-workspace) | MCP-driven conversational CadQuery workspace | Low | Searchable API-docs layer + few-shot examples folder (this skill's `reference/` already covers it); validates the inline-vs-MCP choice |
| [rundiwu/DeepCAD](https://github.com/rundiwu/DeepCAD) | ML model representing CAD as sketch+extrude command sequences | Low | Its one applicable idea, Chamfer distance for golden-mesh regression, is in `evals/run_evals.py`; the ML pipeline was never applicable |
| [CodeGraphContext/CodeGraphContext](https://github.com/CodeGraphContext/CodeGraphContext) | Code knowledge-graph MCP server / CLI | None | Repo navigation and impact analysis during development; not part of the CAD pipeline |
| [Aryo-Zare/cq](https://github.com/Aryo-Zare/cq) | Early-stage single-part CadQuery example | None | Nothing actionable (one file, no docs) |
| [welch52553-byte/Vibe-Cading](https://github.com/welch52553-byte/Vibe-Cading) | OpenSCAD-wasm + Three.js viewer where you click faces to name them | Low-Medium | Face-naming JSON annotations giving the model stable geometric references for edits |
| [SadilKhan/Text2CAD](https://github.com/SadilKhan/Text2CAD) | NeurIPS 2024 transformer generating B-rep sketch+extrude sequences from text | Medium | Beginner-to-expert multi-level prompt annotations for prompt design; dataset for eval (skip the ML pipeline) **Open:** blocked on a DeepCAD-sketch -> CadQuery converter ([details](#text2cad)); metric - prompt-difficulty tiers ([details](#metric-prompt-difficulty)). |
| [yas1nsyed/CADomatic](https://github.com/yas1nsyed/CADomatic) | FreeCAD parametric Python script generation via Gemini | Low | Planned VLM image-similarity feedback loop; parametric editable-script output (FreeCAD API differs from CadQuery) |
| [rystm01/text-to-cad](https://github.com/rystm01/text-to-cad) | Plain NL -> OpenSCAD web app | None | Minimal; basic NL-to-code round-trip only |
| [niklasmh/ClaudeCAD](https://github.com/niklasmh/ClaudeCAD) | Web multimodal (sketch / text / voice) 3D-print assistant | Low | Normal maps to aid the model's spatial understanding; draw-on-model feedback for refinement |
| [lauvww/VibeCading](https://github.com/lauvww/VibeCading) | Local AI workbench driving SolidWorks via structured CAD operations | None | Backend-agnostic CAD-operation abstraction (proprietary backend, not applicable here) |
| [ierror/synaps-cad](https://github.com/ierror/synaps-cad) | Rust OpenSCAD IDE (Bevy / csgrs / genai) with AI chat | None | IDE-level concerns; nothing actionable for a code-gen skill |
| [AnCode666/multiCAD-mcp](https://github.com/AnCode666/multiCAD-mcp) | MCP server controlling AutoCAD / ZWCAD / GstarCAD / BricsCAD via COM | Low | Consolidating many commands into a few "unified" tools to cut token overhead (this skill avoids MCP by design) |
| [materializr-cad/materializr](https://github.com/materializr-cad/materializr) | Manual OpenCASCADE (B-rep) parametric CAD app for makers, C++/ImGui, not AI-driven | Low | Validation-first operations that refuse to execute on bad geometry (parallels this skill's gate); otherwise GUI-app concerns |
| [PenTest-duck/VibeCAD](https://github.com/PenTest-duck/VibeCAD) | HackHarvard 2025 "Cursor for CAD": sketch + voice + gesture -> OpenSCAD | Low | Multimodal inputs (sketch-to-3D, voice editing) as a front-end idea; not core to a code-gen pipeline |
| [prashanthbestha480-stack/VibeCAD](https://github.com/prashanthbestha480-stack/VibeCAD) | FastAPI + Three.js + Claude Sonnet 4.5 NL-to-model with a custom (non-CadQuery) representation | None | Minimal; reinforces the case for a real code-CAD kernel over a bespoke representation |
| [AkytharPandaaa/PandaAidedDesign](https://github.com/AkytharPandaaa/PandaAidedDesign) | Collection of parametric OpenSCAD print models (cable-tie brackets, etc.) | Low | Example parametric part patterns; not a tool or library |
| [Rahix/FreeCAD-addons](https://github.com/Rahix/FreeCAD-addons) | Curated directory of community FreeCAD plugins | None | Nothing actionable (plugin index, no 3D-print or AI focus) |
| [theosib/FreeCAD-MCP-Server](https://github.com/theosib/FreeCAD-MCP-Server) | FreeCAD MCP server exposing live document state (topology, sketch DOF, recompute diffs, viewport PNG) | Low-Medium | Before/after recompute diffs to track what a change actually did (parallels cadgate's differential comparison); sketch-constraint DOF/conflict analysis -- MCP/FreeCAD-specific |
| [blwfish/freecad-mcp](https://github.com/blwfish/freecad-mcp) | FreeCAD MCP server (32 tools) framed as a "thinking partner", multi-instance via UUID sockets | Low | Integrated diagnostics that turn cryptic FreeCAD report-view errors into structured agent context (echoes this skill's typed `errors`) -- otherwise MCP/FreeCAD-specific |
| [mehsenazizi/mecagent-test-Mehsen-AZIZI](https://github.com/mehsenazizi/mecagent-test-Mehsen-AZIZI) | Take-home test solution: image -> CadQuery via CLIP + GPT-2, syntax + IOU evaluation, CPU-only | Low | IOU-based eval metric (already covered by the VibeCAD entry); otherwise a scoped take-home exercise with no reusable tooling |
| [thereprocase/novel-cad-skill](https://github.com/thereprocase/novel-cad-skill) | Redesign of thereprocase/cad-skill swapping CadQuery for build123d (`ARCHITECTURE.md`): context-manager scoping, attribute selectors, STEP-as-checkpoint between phases, Manifold3d topology validation, a programmatic `gate_enforcer.py` state machine, and a build123d->CadQuery->OpenSCAD fallback router | Low-Medium | Revisit if this skill ever migrates off CadQuery: STEP-as-checkpoint to cut context bloat between phases, Manifold3d validation as a topology check beyond watertightness, and the executable-gate pattern (`.gate.json`) over doc-only checkpoints |
| [yacine-baghli/im2D2code3D](https://github.com/yacine-baghli/im2D2code3D) | 7-hour hackathon exercise: best-effort 2D-image -> CadQuery code generator | Low | Minimal; time-boxed exercise with no reusable tooling beyond validating the image->CadQuery-code framing |
| Proprietary-CAD MCP ecosystem (surveyed via [cyberchitta.cc/cad-llm-tools](https://www.cyberchitta.cc/articles/cad-llm-tools.html): dozens of MCP servers for Fusion 360, SolidWorks, Rhino/Grasshopper, Onshape, AutoCAD, SketchUp, Blender) | Human-directed MCP bridges exposing a proprietary CAD app's native API/COM interface to an AI client | None | None targets a code-CAD kernel this skill can adopt; they confirm the human-directed-MCP-bridge pattern is well covered elsewhere and reinforce (with rishigundakaram/cad-query-workspace, CadQuery/cadquery-contrib mcp-server, multiCAD-mcp above) that this skill's inline, MCP-free design is the deliberate outlier |
| [Zoo Text-to-CAD Machine](https://zoo.dev/zookeeper) | Native B-Rep mechanical output, open ML pipeline. | Low | CadQuery/OCC already emits native B-Rep; the training pipeline isn't reusable by an inline Claude Code skill. Nothing concretely adoptable |
| [CADAM (by AdamCAD)](https://github.com/Adam-CAD/CADAM) | Local-first, UI web app with live parametric sliders. | Low | Live parametric sliders need a GUI this CLI-driven skill doesn't have; duplicate entry, see the more detailed `Adam-CAD/CADAM` row below |
| [Text2CAD (DFKI / NeurIPS)](https://www.dfki.de/web/forschung/projekte-publikationen/publikation/15570) | Autoregressive transformer trained on multi-level CAD specs. | Low | Research training pipeline with no reusable tooling; the multi-level-spec idea duplicates the `SadilKhan/Text2CAD` row above |
| [CAD/CAE Copilot & Multi-Agent-CAD](https://github.com/armpro24-blip/cad-cae-copilot) | Self-correcting agent loops with finite-element validation. | Medium | FEA/structural validation is a genuine gap here (no stress check exists); the self-correcting loop itself duplicates the existing part loop |
| [IntentForge / CadSmith](https://arxiv.org/html/2603.26512v1) | Deterministic verification and self-repairing execution. | Low | Deterministic-verify-then-repair is already this skill's model (`script_lint` -> wrapper -> `quality_gate.py`); duplicates two later rows on the same research thread |
| [Anvilate](https://github.com/clay-good/anvilate) | Mechanical engineer assistant with DFM and structural checks. | Medium | DFM overlaps heavily with `quality_gate.py`/`edge_treatment_check.py`, but structural (stress) checks are a genuine gap |
| [Kerf (Vulos Engineering)](https://github.com/vul-os/kerf) | Offline-first, chat-driven CAD suite powered by OpenCASCADE. | Low | Same OCC kernel as CadQuery, but the description names no concrete mechanism beyond "offline chat CAD" |
| [microsoft/TRELLIS](https://github.com/microsoft/TRELLIS) [TRELLIS](https://trellis3d.net) | State-of-the-art foundational model for Text/Image to high-quality 3D asset generation using structured geometry reasoning. | None | Organic mesh-asset generation, not parametric mechanical CAD; not applicable to a code-CAD kernel |
| [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad) | Agent skills library and harness for LLM/Agent-driven CAD generation, local visual inspection, slicing, and FDM printer automation. | Medium | Duplicate -- same project assessed in detail above (skill decomposition + multi-format export row) |
| [EESJGong/Graph-CAD](https://github.com/EESJGong/Graph-CAD) | Geometry-aware graph representations for LLM-driven text-to-CAD generation using Blender and Python scripting. | Low-Medium | Graph decomposition of part hierarchy is conceptually interesting but Blender/mesh-oriented; doesn't port directly to a parametric-kernel pattern |
| [FishWoWater/Open3DStudio](https://github.com/FishWoWater/Open3DStudio) | Self-hosted local 3DAIGC workspace with mesh generation, auto-rigging, and text-to-3D. | None | Organic asset/character pipeline (rigging, mesh gen), not mechanical parametric CAD |
| [vespo92/AI-CAD](https://github.com/vespo92/AI-CAD) | Open-source web-based AI/LLM workbench converting natural language into parametric 3D CAD geometry (OpenCASCADE WASM engine). | Low | Web-wrapper-around-OCC pattern already covered above (`kernelCAD-web`, Kerf); nothing distinct called out |
| [Adam-CAD/CADAM](https://github.com/Adam-CAD/CADAM) | Browser-based open-source text-to-CAD tool using Anthropic/LLMs to generate parametric OpenSCAD scripts compiled via WebAssembly. | Low | Browser/WASM OpenSCAD generation duplicates the pattern already covered by `lightoshadow/text-to-openscad` above; also a duplicate entry of the `CADAM` row above |
| [SadilKhan/NURBGen](https://github.com/SadilKhan/NURBGen) | LLM-driven high-fidelity text-to-CAD generation using NURBS modeling pipelines. | Low | NURBS/freeform-surface fidelity targets organic shapes; this skill's parts are box/bracket/enclosure primitives, not freeform surfaces |
| [Gustavo-Paris/3dprint-generator](https://www.google.com/search?q=https://github.com/Gustavo-Paris/3dprint-generator) | Self-hostable natural language chat pipeline turning prompts directly into printable 3D models and slicer-ready files. | Low | Self-hostable chat-to-print pipeline, but no technical detail beyond that; nothing concrete to adopt |
| [jabarkle/CADSmith](https://github.com/jabarkle/CADSmith) | Multi-agent CAD generation with programmatic geometric validation, vision-language model judging, and iterative refinement. | Medium | Architecture closely parallels this skill's own pipeline (programmatic validation + VLM judging + iteration); worth a direct comparison for divergent techniques, but nothing distinctly new stated |
| [JonFermin/cadsmith](https://github.com/JonFermin/cadsmith) | Claude Code skill suite for parametric 3D models (build123d/CadQuery) with interactive Three.js previews. | Medium | Interactive WebGL previews are a genuine gap versus this skill's static matplotlib previews; direct Claude-Code/CadQuery analog worth watching |
| [pranjalbhatia710/cadsmith](https://github.com/pranjalbhatia710/cadsmith) | Self-correcting text-to-CAD agent built on CadQuery, executes code, measures geometry, and loops until validation passes. | Low | Validates this skill's own execute-measure-validate loop design but describes nothing beyond it |
| [jzjzzzzzzz/IntentForge](https://github.com/jzjzzzzzzz/IntentForge) | Deterministic CAD intent pipeline, editable model state, structured artifacts, and validation reports. | Low-Medium | Overlaps with `BUILD_PLAN.json` + `quality_gate.py`'s structured reports; duplicate of the same "IntentForge" concept as the row above and the `Text2CAD (MLYengineering)` row below |
| [monicapserrano/text_to_cad](https://github.com/monicapserrano/text_to_cad) | Self-trained AI model for decoding primitive shapes and parameters from text, generates FreeCAD files. | None | Stale, primitives-only, custom (non-LLM) model |
| [sidbalasubramanian007/Aipex-Lab-Research](https://github.com/sidbalasubramanian007/Aipex-Lab-Research) | Benchmarking text-to-CAD models (Zero-To-CAD-Qwen3-VL-2B vs. Qwen3.5-2B), prompt rewriting, and feedback loops. | Low | Benchmark methodology, not reusable tooling; a distant cousin of `evals/run_evals.py`'s scoring approach at best |
| [Text-to-CadQuery/Text-to-CadQuery](https://github.com/Text-to-CadQuery/Text-to-CadQuery) | Data annotation, model training, inference, and evaluation pipelines for CadQuery-based text-to-CAD. | High | Duplicate -- same project assessed in detail in the `Text-to-CadQuery (arXiv 2505.06507 + code)` row above; open item [#430](https://github.com/crjeder/cq-design/issues/430) |
| [vasparshin/text-to-3d-print](https://github.com/vasparshin/text-to-3d-print) | End-to-end pipeline: Zoo Agent API for CAD, geometric verification, slicing, and pre-flight checks for 3D printers. | Medium | Actually invoking a slicer for pre-flight checks (vs. this skill's DFM heuristics) is a genuine capability gap; the Zoo Agent CAD backend itself isn't portable |
| [cprakash64/CAD-Maker (LunaiCAD)](https://github.com/cprakash64/CAD-Maker) | Plain-English CAD studio with structured intent, trusted local CAD generators, manufacturability feedback, and export-ready STL/STEP. | Low | Structured intent and manufacturability feedback duplicate `BUILD_PLAN.json`/`quality_gate.py`; no new mechanism described |
| [KnuckKnuck0123/naturalcad](https://github.com/KnuckKnuck0123/naturalcad) | Conversational CAD platform for prompt-to-parametric models, iterative refinement, and STEP/GLB/STL export with build123d. | Low | Generic conversational/iterative pattern already covered by `talkcad` and `cad-khana` above |
| [drogertieni/text-to-cad-studio](https://github.com/drogertieni/text-to-cad-studio) | Browser-native parametric CAD: natural language → build123d → Pyodide (WASM) → STEP/DXF, with click-to-edit features. | Low-Medium | In-browser Pyodide execution is a distinct technical approach, but this skill already executes CadQuery directly via subprocess; not portable, click-to-edit is a GUI feature |
| [Anie0205/Text-to-CAD-using-Gemini](https://github.com/Anie0205/Text-to-CAD-using-Gemini) | Lightweight full-stack system using Google Gemini to generate OpenSCAD/CATScript, with Three.js preview and STL export. | Low | Minimal, limited to OpenSCAD, no depth beyond basic NL-to-code |
| [ai-cad-labs/ai-cad](https://github.com/ai-cad-labs/ai-cad) | Multi-agent mechanical CAD harness: agents plan, write CadQuery, render, critique, repair, and validate with DFM/DFA rules. | Medium | Architecture is nearly identical to this skill's own phased pipeline (plan/write/render/critique/repair + DFM); worth comparing for divergent DFM/DFA rule coverage |
| [ai-cad-labs/ai-cad-pydanticai](https://github.com/ai-cad-labs/ai-cad-pydanticai) | PydanticAI-based multi-agent CAD design system with vision feedback loops and DFM/DFA rulebooks. | Medium | Externalizing DFM/DFA checks into versioned, data-driven "rulebooks" (vs. this skill's code-embedded checks) is a genuinely adoptable structural idea |
| [nludd25/text-to-cad](https://github.com/nludd25/text-to-cad) | Skills library for CAD, robotics, and hardware design agents, with benchmarks and local review tools. | Low | Generic grab-bag description; "local review tools" is too vague to extract a concrete idea |
| [andreyka/forma-ai-service](https://github.com/andreyka/forma-ai-service) | Multi-Agent System, build123d, PyVista Visual Feedback Loop, RAG, STEP/STL Export. | Low | PyVista is a marginal alternative to this skill's matplotlib/trimesh preview stack; RAG-grounded generation is generic and already implicit in the `reference/` folder |
| [outerreaches/talkcad](https://github.com/outerreaches/talkcad) | OpenSCAD Agent, Real-Time WebGL Preview, Web Search Integration, Design Rule Skills. | Medium | Duplicate -- same project assessed in detail in the `outerreaches/talkcad` row above |
| [reetm09/agentic3d](https://github.com/reetm09/agentic3d) | AutoGen Framework, OpenSCAD, VLM Screenshot Evaluation, Modality-Switching Loop. | Low-Medium | "modality-switching" (code-gen vs. vision-driven iteration chosen per task) is an interesting framing but underspecified here |
| [Pan-Chera/Multi-Agent-CAD](https://github.com/Pan-Chera/Multi-Agent-CAD) | Multi-Body Interlocking, Print-in-Place Constraints, Clearance Gap Tuning. | Medium | Squarely overlaps `kinematic_check.py`/`plate_clearance_check.py`/`minimal_cutout_search.py`; same problem domain even without a detailed new mechanism |
| [flowful-ai/cad-skill](https://github.com/flowful-ai/cad-skill) | Claude Code / Agent Skill, CadQuery, Parametric Enclosures, FDM Design Rules. | Medium | Closest direct analog to this exact skill (same stack: Claude Code + CadQuery + FDM rules); worth periodic diffing, though no specific new mechanism is named |
| [Text2CAD](https://github.com/MLYengineering/Text2CAD) | Contract‑Driven, Agentic CAD Generation with Deterministic Execution | Medium-High | READMEd in full: a concrete 7-stage pipeline (Planner/Implementation/Validation/Repair/Execution/Evaluation/Learning agents over FreeCAD) built on the same "LLMs reason, deterministic tools decide" philosophy as this skill. The Repair Agent's rule-bound, non-rewrite patches and the Learning Agent's cross-attempt failure aggregation are genuinely adoptable refinements to `quality_gate.py`'s fix loop, which today just re-prompts `claude -p` rather than applying scoped patches or learning across attempts **Open:** TODO Top 10 #3 ([details](#text2cad-mlyengineering-repair-and-learning)). |
| https://yotown.com/ | A 3D + AI Ecosystem for the Physical World. Yo.Town 3D reconnects real life and the virtual world through spatial computing, AI, multimedia, and advanced 3D printing. We turn abstract digital ideas into tangible, gravity-aware 3D experiences. | None | Marketing page, no code repository, nothing to evaluate |
| [CadAgent](https://github.com/SSSSSia/CadAgent) | An LLM Agent-powered FreeCAD workbench that generates and modifies 3D mechanical models through natural language descriptions. | High | Several concretely adoptable, non-duplicate ideas: **Token Budget Management** (directly relevant to this skill's context-heavy part loop), **Smart Clarification Policy** (auto-assume reasonable defaults instead of always stopping to ask), and **Undo/Rollback via automatic snapshots** (a simpler cousin of the checkpoint-branching idea from ClawSCAD/ClawdCAD above); Progressive Context Injection is also worth a look for `part.md` prompt sizing **Open:** token budget management = [#432](https://github.com/crjeder/cq-design/issues/432) (done: openspec change `part-loop-token-budget`); undo/rollback snapshots = [#433](https://github.com/crjeder/cq-design/issues/433); smart clarification policy = [#342](https://github.com/crjeder/cq-design/issues/342). |
| [cad-agent](https://github.com/pranjalbhatia710/cad-agent) | tiny local CLI for standard parts (no llm?) | Low | READMEd in full: confirmed no LLM integration (only a roadmap item); it's a deterministic "typed part spec -> OpenSCAD" compiler for a handful of primitives (mounting plates, hollow boxes). The "CAD primitive compiler" framing is reasonable but minor, and already implicit in this skill's `blocks/` library |
| https://github.com/PranavChahal/sphaire-web | Geometry validation and FDM, SLA, or CNC-oriented DFM checks, Color, metallic/roughness, image textures, and optional AI materials | Medium | READMEd in full: a browser CAD app (OpenCascade/Replicad WASM + Babylon.js) that decouples AI generation from geometry creation by routing text-to-CAD requests down a *parametric* path (CadQuery/Replicad-equivalent, for mechanical parts) or an *organic* mesh-gen path -- that request-triage pattern is a genuinely useful idea for Phase 0/2 sourcing triage. DFM-for-FDM/SLA/CNC and "code is the source of truth" duplicate what this skill already does; material/texture rendering is out of scope |
| https://github.com/abpyu/text-to-cad-local-chat | multimodal model routing, spatial relationship constraints from images, multi-turn code inheritance, and incremental modifications | Medium | READMEd in full, confirms the concrete value: "subsequent conversations inherit the previous model code, enabling continuous adjustment of dimensions, positions, directions and structures" -- exactly the incremental-edit pattern `part.md` currently lacks (a revision request effectively regenerates the whole script); a local vision model deriving spatial relationships from reference images ties to Phase 0 sourcing from photos |
| https://github.com/aarohkandy/ai-cad | planner-first | Low-Medium | READMEd in full: a plan-then-compile-then-execute CadQuery pipeline where the planner states its assumptions about missing dimensions explicitly, paralleling `BUILD_PLAN.json`/`request_log`; a deterministic rule-based planner fallback for when no LLM is available isn't relevant to a Claude-only skill, and the README itself admits the CadQuery execution path is still a stub ("has never met a real CadQuery"), limited to 5 shape families |
| https://github.com/natgluons/AI-Fusion360-Godot-Design | tune objects using Bayesian optimization | Medium | READMEd in full, confirms a concrete, transferable technique: a `scikit-optimize` "black-box tuning" loop that samples design parameters, simulates/scores each candidate, and iterates without needing an explicit performance model -- directly applicable to auto-tuning a part's dimensions against an objective (mass, clearance, print time) in this skill; the Fusion 360/Godot backend itself isn't portable |
| https://github.com/ReverseZoom2151/harnesscad | Soundness, not completeness. CAD operations are verified before the kernel runs them | High | READMEd in full and substantive: pre-kernel verification with named diagnostics (e.g. catching "fillet radius exceeds half the smallest extent" symbolically *before* the OCC call, instead of after a boolean failure) is a real gap versus `script_lint.py`'s AST-level (geometry-unaware) pre-flight lint; its "measured gate" (certify only when independent measurement predicates pass) already matches this skill's philosophy and could sharpen it. Cross-checking against 13 independent kernels is overkill for a single-kernel (CadQuery) skill and not worth adopting wholesale **Open:** [#434](https://github.com/crjeder/cq-design/issues/434). |
| https://github.com/OzAILabs/Claude-To-Print | multi-color | High | READMEd in full: a close, substantive analog (a Claude Code skill using build123d instead of CadQuery, with a staged design-brief -> parametric-script -> deterministic-export -> mesh-QA -> visual-feedback pipeline nearly identical to this skill's own). Concretely adoptable: **multi-color/multi-material 3MF export** via `lib3mf`, splitting a part into named color regions and exporting a pre-colored 3MF for AMS-style multi-filament printers -- a genuine capability gap in `threemf_multi.py`, which currently tracks named unions/plates but not per-region color **Open:** [#435](https://github.com/crjeder/cq-design/issues/435). |
| https://github.com/natgluons/CAD-modeling-app | GUI (or point-and-click) interactions | Low | READMEd in full: this repo is effectively a fork/mirror of Zoo's (KittyCAD) `modeling-app`. GUI point-and-click and code editing both mutate the same underlying KCL code representation, rendered via a remote GPU geometry-engine service over WebSockets. "Code representation is the single source of truth even for GUI actions" validates this skill's own design but adds nothing new; the hosted-rendering-service dependency is the opposite of this skill's offline, subprocess-based approach |
| https://github.com/SmartAI/Chamfer | benchmarks | Medium-High | READMEd in full: not a distance metric but a lean TypeScript CLI agent (multi-provider LLM, build123d/Fusion backends) that validates output with an objective "geometry-kernel oracle" grading exported STEP files, and reports large efficiency gains over Claude-Code-style agents on identical prompts (5.9x cheaper, 3.2x faster, 6.3x fewer tool calls). Worth studying specifically for cutting this skill's own tool-call/round-trip overhead in the part loop, not just for its benchmark methodology **Open:** telemetry = TODO Top 10 #1; failure-mode mining #4; reconciliation pass and output-token economy #6; assumption pinning #5; also fold verification into the build call ([details](#fold-verification-into-build-call)), render economy ([details](#render-economy)), warm kernel process ([details](#warm-kernel-process)), context-surface audit ([details](#context-surface-audit)), held-out eval method ([details](#eval-method-held-out-set)). Not adopted: STEP kernel-oracle check (overlaps `cq_verify.py` / `script_lint.py`). |
| https://github.com/SpatiaOS/Procedura | MIT agentic system: text prompt -> editable parametric OpenSCAD program of named parts joined by typed mates; render, critique, patch loop | Medium | Mating-feature library (pegs, sockets, bolt patterns, snaps), compile-check before accepting a program, trajectory logging. OpenSCAD only, no printability checks |
| https://github.com/gizmuf/voice-to-3d-print | Pulsai 3D: AGPL AI-first parametric CAD (build123d); chat / voice / images -> editable models and print files | Medium | Revision records (source, parameters, mesh hash) and the rule that a failed build never replaces the last valid model (see the undo/rollback idea). AGPL: patterns only |
| https://github.com/SpatiaOS/P3D-Bench | Benchmark: can multimodal LLMs write parametric 3D programs (CadQuery output); scores executability, geometric fidelity, topology, part structure | Medium | Metric set and staged infer-compile-score pipeline for `evals/`; code MIT, dataset non-commercial |
| bernhard-42/jupyter-cadquery | Jupyter viewer for CadQuery | None | Evaluated and rejected in the TODO skill-improvement list: no viewer in this pipeline |
| https://github.com/filaPro/cad-recode | ICCV 2025: point cloud -> CadQuery code; models and datasets on Hugging Face | Medium | Source for the reverse-engineer-mesh backlog item and a CadQuery corpus; check LICENSE.md before reuse |
| https://github.com/JBpeople/ai-cadquery | MIT FastAPI + React web app: natural language -> CadQuery -> STL / STEP / .py export | Low | Sample prompts for printable parts (brackets, gears) as eval requests; nothing else beyond the existing part loop |
| https://github.com/Mr-Though/cadquery-skills | Claude Code / OpenCode skills for CadQuery 2.8.0 with a platform-neutral `core/` (system prompt, style guide, API cheatsheet, patterns, examples) | Medium | Diff its `core/` references against `reference/CadQuery Pattern Reference.md` for missing API coverage; no printing constraints |
| https://github.com/danwahl/cadqueryeval | Inspect AI benchmark: 25 CadQuery part descriptions run in a Docker sandbox, STL graded against reference geometry | Medium-High | Mesh gates (every edge shared by exactly two faces, single component, bbox, volume, Chamfer + Hausdorff), merge near-duplicate vertices before checks, seed RNG, rescore stored logs without model calls, accept alternate references; the 25 tasks as extra eval cases |
| https://get-quot3d.com/technology | Instant quoting with a purpose-built slicing engine (commercial, no code) | Low | Nothing actionable |
| https://multipart3d.com/ | Splits large parts (name-only entry, not read) | Low-Medium | Auto-split for parts larger than the bed; relates to the backlog item on covering more of the print workflow |
| https://github.com/estampo/estampo (also [PyPI](https://pypi.org/project/estampo/)) | Build system for reproducible prints: one TOML (parts, slicer overrides, printer targets) drives OrcaSlicer/CuraEngine CLIs; bin-packs plates, pins slicer profiles and Docker image, CI action; Apache-2.0, beta (0.4.5), takes STL/STEP/3MF | Low-Medium | Downstream consumer of our output, not a competitor. Implemented as `--formats estampo` (openspec change `export-estampo-toml`); pin-the-profile pattern still open. Its `validate` checks setting names only, no geometry or print safety, so nothing for the quality gate |
| https://github.com/pfrankov/slicer-copilot | Node CLI: an LLM proposes slicer-setting changes for a Bambu `.3mf` project, geometry untouched | Medium | Guardrail pattern (model may only touch an allowlisted parameter set, per-change rationale, dry-run preview); fits the backlog item on calculating and exporting slicer parameters |
| https://deepwiki.com/jarczakpawel/OrcaStudio/3-core-slicing-engine-(libslic3r) | Wiki of the libslic3r core slicing engine | Low-Medium | Reference if support volume is ever computed with a real slicer instead of the overhang model (see NSV score) |
| https://github.com/VinukaThejana/slicer_rs | Rust API for print cost | Low | Nothing beyond the cost calculators below |
| https://github.com/GladiusSlicer/GladiusSlicer | Rust slicer, old | Low | Nothing |
| https://github.com/khushiyant/kerf | Open IR for mesh -> G-code with `kerf verify` / `kerf diff` (`pykerf.verify_gcode` returns JSON); planar only, resolution-bounded | Medium | G-code verification for the G-code simulator backlog item: check a sliced print deposits the expected material, compare slicers |
| https://github.com/Ultimaker/CuraEngine | Cura slicing engine (AGPL) | Low-Medium | Optional external for real print time / support volume; never bundled |
| https://github.com/prusa3d/PrusaSlicer | PrusaSlicer (AGPL) | Low-Medium | Optional external for real print time / support volume; never bundled |
| https://github.com/Snapmaker/OrcaSlicer | Snapmaker's OrcaSlicer fork for the U1: same engine, adds Snapmaker profiles, LAN/WAN device control, extra paint modes, Full Spectrum layer-alternating color mixing (beta); reported ~4000 commits behind upstream (July 2026) | Low | Not needed for headless G-code: upstream Orca 2.4.0 emits U1 motion settings and 2.4.1 adds U1 nozzle profiles. Bump estampo's Orca pin to >= 2.4.1 for U1. Unverified: whether its tool-change / prime-tower G-code differs from upstream |
| https://github.com/steenfeldt/mica-slicer | Rust FFF slicer, AGPL-3.0, alpha: `mica` CLI + GUI with byte-identical G-code, reads PrusaSlicer INI and Orca JSON profiles, validated against PrusaSlicer 2.9.6 / Snapmaker Orca incl. U1 (4 tools), Marlin 2 / Klipper output, MCP server | Medium | Best fit for "same input, same output" philosophy; candidate second estampo backend once out of alpha. README warns it may damage printers; single maintainer |
| https://github.com/slicerx-oss/slicerx | Rust slicer/CAD core (not a fork, uses Orca/Prusa setting names), Apache-2.0, pre-alpha (started September 2026): `sx` CLI, C ABI, MCP server, variable-width walls, adaptive layers | Low | Too early; revisit if it matures (permissive license is the draw) |
| https://github.com/oozebot/preFlight | PrusaSlicer fork with a rewritten engine ("Luminary"), AGPL-3.0, GUI-focused, imports Prusa/Super/Orca bundles; no CLI documented | Low | Nothing for a headless pipeline |
| https://github.com/ThymeKeeper/fable-slicer | Rust FFF slicer, AGPL-3.0, CLI + egui GUI, Klipper only, 3 printer profiles, toolchanger without purge tower | Low | Hobby scope; nothing to adopt |
| https://github.com/telecos/lib3mf_rust/tree/main/tools/slicer | lib3mf crate sample: 3MF -> per-layer PNG cross-sections, no G-code, MIT | Low | Not a slicer for FFF |
| https://dragonfruit-slicer.com/docs/dev/slicing-engine/ | Rust resin (MSLA) slicer, AGPL-3.0: .ctb/.goo/.nanodlp output | None | Wrong process (resin) |
| https://github.com/jkga/3dpcalc | 3D print cost calculator | Low | Cost formula reference only |
| https://github.com/Gluhy/3d-print-pricer | 3D print cost calculator | Low | Cost formula reference only |
| https://github.com/VishalPatra/3dprintcostcalculator | 3D print cost calculator | Low | Cost formula reference only |
| https://github.com/AndreasReitberger/3D-Print-Cost-Calculator | 3D print cost calculator | Low | Cost formula reference only |
| https://github.com/pyrech/gcode-estimator | G-code print time / cost estimator | Low-Medium | Candidate estimator for the G-code simulator item next to `klipper_estimator`; not evaluated |
| https://create.slant3d.com/ | Building-blocks style configurator example | Low | Not evaluated |
| https://completecalculators.com/calculators/3d-printing/infill-weight-strength-calculator | Infill weight / strength calculator | Low | Formula reference for the weight estimate in the G-code simulator item |
| https://github.com/JustinSDK/cqMore | Adds more fundamental API to CadQuery (JustinSDK) | Medium | Candidate helper / block source; see Details: cqMore and cqterrain |
| [medicationforall/cadqueryhelper](https://github.com/medicationforall/cadqueryhelper) | Small CadQuery primitive helpers (25 stars, active) | Low-Medium | Open: borrow individual functions for `blocks/` (reimplement) -- [details](#cadqueryhelper) |
| [medicationforall/cqterrain](https://github.com/medicationforall/cqterrain) | CadQuery terrain/tabletop generators; rated High usability in `Block_Sources.md` | Medium | Open: block candidates -- [details](#cqterrain) |
| [BOSL2](https://github.com/BelfrySCAD/BOSL2) / [NopSCADlib](https://github.com/nophead/NopSCADlib) / [MCAD](https://github.com/openscad/MCAD) | OpenSCAD libraries | Low-Medium | Reference only (formulas, standard-part sizes); BOSL2 attachment concept -> [BOSL2-style anchors](todo-joints.md#bosl2-style-anchors). No import possible |
| [cqparts/cqparts](https://github.com/cqparts/cqparts) | CadQuery parts/assembly wrapper framework, unmaintained since 2020 | Low | Not adopted: assembly abstraction conflicts with the direct-Workplane block pattern -- [details](#cqparts-not-adopted) |
| [michaelgale/cq-gridfinity](https://github.com/michaelgale/cq-gridfinity) | Pure-CadQuery Gridfinity generator | done | Done: reimplemented as `blocks/gridfinity.py` |
| [sameer/orient-stl](https://github.com/sameer/orient-stl) | FDM orientation search via DIRECT global optimization | Medium | Open: overhang-area + slice-count fitness as a cross-check score in `print_orientation.py` -- [details](#orientation-scoring-orient-stl) |
| CADReasoner (CVPR 2026) / CADCodeVerify ([arXiv 2410.05340](https://arxiv.org/abs/2410.05340)) | Render -> auto-generated validation questions -> regenerate loop | Medium | Open: feed preview renders + check questions into the gate's correction prompts -- [details](#iterative-visual-feedback-repair) |
| FreeCAD-AI | LLM FreeCAD agent with per-project design-rule file (`AGENTS.md`) | Medium | Open: per-project FDM design-rule file consumed by the gate -- [details](#diagnostics-as-assertions) TODO Top 10 #9. |
| [ProCAD](https://arxiv.org/abs/2602.03045) | Clarify-then-generate for text-to-CadQuery | Medium-High | Ask ONLY when necessary; question budget and skip escape hatch -- see Details: spec audit ambiguity categories **Open:** spec audit with named ambiguity categories ([details](#spec-audit-ambiguity-categories)); eval cases = TODO Top 10 #10 ([details](#under-specified-eval-cases)). |
| [LLM4CAD-Editor](https://arxiv.org/abs/2606.20607) | Edit-intent taxonomy for CAD editing | Low-Medium | Functional / operation / parameter intent levels; already mirrored by typed `request_log` entries |
| [CADDesigner](https://arxiv.org/abs/2508.01031) | Requirement-analysis stage before CAD generation | Low-Medium | Prior art for Phase 1 requirements capture (`REQUIREMENTS.md` already shipped) |
| [SEG / ODPO](https://arxiv.org/abs/2511.16434) | Self-supporting shape generation; defines the Normalized Support Volume score | Medium | NSV = support volume / model volume as a scale-invariant orientation and gate score; model itself has no public code -- see Details: NSV score **Open:** NSV score as gate / orientation objective ([details](#nsv-score)). |
| [rishigundakaram/cadquery-mcp-server](https://github.com/rishigundakaram/cadquery-mcp-server) | CadQuery MCP server with `verify_cad_query` (geometry vs natural-language criteria) | Low-Medium | LLM intent-match verifier; overlaps the cadgate-style item -- see Details: verify-against-criteria tool |
| [aguera](https://github.com/pzfreo/augura) | Misspelled duplicate of `pzfreo/augura` | Medium | Duplicate -- assessed in the `pzfreo/augura` row above |
| [Quiddity](https://github.com/pzfreo/quiddity) | Deterministic geometry-only feature recognition for STEP / B-Rep (holes, counterbores, bosses, slots, pockets, ribs, fillets, chamfers, patterns) on build123d/OCP; JSON records, placement-independent local frames; Apache-2.0, 0.x | Medium | Read the README: a measured check that the built solid actually has the planned features (hole count / diameter, counterbore depth, slot width) vs `BUILD_PLAN.json`, which `cq_verify.py` / `measure_stl.py` cannot report today; also the recognition half of importing vendor STEP (see `kernelCAD-web`). Pulls in build123d next to CadQuery (same OCP), so optional external at most |
| [wormgear.studio](https://wormgear.studio/) ([pzfreo/worm-gear-3d](https://github.com/pzfreo/worm-gear-3d)) | Browser (Pyodide) + `pip install wormgear` CLI generating cylindrical / globoid worm gear pairs (DIN 3975 profiles, virtual hobbing, keyways, DD-cuts) to STEP/3MF/STL from a `design.json` | Low-Medium | Read the site: worm gears are a gap next to `cq_gears` (spur/helical only); the JSON -> STEP CLI fits the same "downloadable external resource in `planning_notes`" route. License not stated on the site, check the repo before more than that |
| [forgent3d/forgent3d-desktop](https://github.com/forgent3d/forgent3d-desktop) | MIT desktop viewer that a coding agent (Claude Code / Codex) runs alongside: build123d `part.py` + `params.json` packages under an `asm.xml`, Three.js preview via MJCF, optional MuJoCo joint simulation | Low-Medium | Read the README: viewer-only materials/colors kept in `params.json` apart from geometry; MuJoCo simulation of joints as a stronger cousin of `kinematic_check.py`'s sweep. The rest (desktop GUI, screenshot + bbox checks) is already this skill's loop |
| [ForgeCAD/forgecad-public-kit](https://github.com/ForgeCAD/forgecad-public-kit) | Public kit for the hosted ForgeCAD product (forgecad.io): JS/TS code-CAD by agents, exporting simulation assets (OpenUSD / MJCF / URDF / STEP); MIT, 3 commits | Low | Read the README: almost no detail (no kernel, validation or agent mechanism described); robotics-sim export targets are outside a print-focused skill |
| [amagine-ai/Amagine3D](https://github.com/amagine-ai/Amagine3D) | Apache-2.0 build123d system (6.3k stars): product description + reference images + key dimensions -> printable hardware enclosure built around its internal components, editable source, STEP/STL/3MF | High | Read the README: component-first layout (mounts and interfaces before the shell), one "semantic scene" per generation recording parts / features / interfaces / materials, covers / hinges / latches developed together with assembly clearances and print tolerances, collision checks along a defined motion path. Closest high-traction match to Phase 2 and multi-part assemblies; compare its scene record against `BUILD_PLAN.json` **Open:** [#436](https://github.com/crjeder/cq-design/issues/436). |
| [jdilla1277/agentcad](https://github.com/jdilla1277/agentcad) | Apache-2.0 CAD CLI + MCP for coding agents (build123d default, CadQuery compatibility mode); execution, STEP / mesh export, render, metrics, validation, diffing; skill via `npx skills add jdilla1277/agentcad-skill` | Medium-High | Read the README: strict JSON on stdout, progress on stderr; published CADGenBench gains (48% higher CAD score, 2.5x valid outputs vs direct build123d with GPT-5 Nano; 80/81 valid in a later run). Best published evidence for the tool-boundary design; a head-to-head via `cadgenbench_run.py` is possible. src/agentcad/helpers.py as source for building blocks |
| [wzyn20051216/solidworks-automation-skill](https://github.com/wzyn20051216/solidworks-automation-skill) | MIT skill + MCP toolkit (1.5k stars) driving SolidWorks from Codex / Claude / Cursor with result verification | Low-Medium | Read the README: SolidWorks-only, code not usable. Transferable: "tool success is not task success" (dimension read-back after rebuild) and a per-subskill maturity status (`verified` / `stable` / `pilot`) that could label `blocks/inventory.json` entries |
| [heyixuan2/bambu-studio-ai](https://github.com/heyixuan2/bambu-studio-ai) | MIT agent skill for Bambu Lab printing: find models (MakerWorld / Printables), generate or design them, open in Bambu Studio, monitor the print; featured in Bambu Lab's official skill showcase | Medium | Read the README: routes precision parts to exact parametric modeling and decorative parts to AI mesh generation (the sphaire-web triage idea, proven in use); end-to-end to printer monitoring, beyond this skill's delivery boundary |
| [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) | MIT FreeCAD MCP server (3.1k stars, most-starred CAD MCP): create / edit models, run Python, inspect documents, FEM | Low | Read the README: battle-tested, but the human-directed MCP-bridge pattern this skill avoids by design; nothing to adopt |
| [Shpigford/nurb](https://github.com/Shpigford/nurb) | Agentic CAD app for 3D printing on OCCT B-rep (653 stars, license unclear): describe, live viewer with sliders, print checks, 3MF | High | Read the README (re-read 2026-11-22): 15 printability rules with findings pinned to the faces they fired on -- the ones `quality_gate.py` lacks are build-volume fit, floating first-layer regions, blind-hole flat ceilings, free-standing thin pins and too-small text strokes ([#403](https://github.com/crjeder/cq-design/issues/403), done); print time / grams from the user's own OrcaSlicer or Bambu Studio; 3MF with check-justified print settings embedded (brim when corners will lift); voxel stress simulation quoting breaking load against layer adhesion; measured "reference cards" (phone scan) the AI may not guess, with two-way deviation reports. Check the license before more than patterns (FSL-1.1-MIT). Measured values with provenance are done, inside `parameters.py`. **Open:** [#437](https://github.com/crjeder/cq-design/issues/437) (phone scans, two-way deviation reports, 3MF print settings; slicer print time dropped). |
| [kerryshi/cad-agent](https://github.com/kerryshi/cad-agent) | MIT, parked: English -> frozen pydantic spec -> CadQuery -> spec-derived verification -> OrcaSlicer slice check -> Bambu P2S print; 13-task benchmark, 80 tests | Medium-High | Read the README: the codegen agent never writes its own checks; every assertion derives from the frozen spec, and each gate ships "refuse-first" sabotaged parts (thin walls, missing posts) that the owning check must reject -- mutation testing for `quality_gate.py`. Benchmark: schema-constrained local 8B extracts specs perfectly, codegen needs a frontier model |
| [Anthonyhangprinter/maker-agent](https://github.com/Anthonyhangprinter/maker-agent) | MIT fully-local build123d agent (observe-edit loop, deterministic gate, multimodal critic) on one 24 GB GPU; v1.0 is a findings release | Medium-High | Read the README: "measure, don't claim" with negative results kept. Best-of-3 first-turn sampling doubled acceptance (5/22 -> 10/22) and cut suite time 42%; removing the planning brief helped a small model; gate vs blind human review 9/11 after adding interference checks; QLoRA fine-tune no gain. Inputs for TODO Top 10 #1 / #4 , benchmark source |
| [ReshefElisha/jarvis-onshape-mcp](https://github.com/ReshefElisha/jarvis-onshape-mcp) | Claude Code plugin driving Onshape: structured "truth" on every mutation, multi-view renders, vision-decomposition skill, drawing OCR | Medium | Read the README: per-feature geometric delta (bbox / part count / mass) before any render; `vision-decompose` zoom-and-describe pass on a reference image before building (benchmarked in `RESEARCH.md`); Tesseract OCR of drawing callouts; `compare_to_reference` composite. Relevant to Phase 0 sourcing from photos / drawings; Onshape backend not portable |
| [benmfzen/inanimatus](https://github.com/benmfzen/inanimatus) | MIT method docs + CadQuery Claude Code skill + two worked examples with geometry tests and CI | Medium | Read the README: "images are not a spec" (vision for intent, explicit numbers for geometry); shapes specified as dimensioned profiles on Z-planes joined by lofts; distilled from failed projects |
| [Kai-Jungsthoefel/SOMA](https://github.com/Kai-Jungsthoefel/SOMA) | GPL-3.0 desktop app: any CLI agent (Claude Code / Codex / Gemini CLI) writes CadQuery, SOMA rebuilds and shows it; bundles Python, CadQuery, Git, CalculiX | Medium | Read the README: agent-agnostic `soma build` / `analyze` / `render` CLI plus a project `AGENTS.md`; git commit per version; bundled CalculiX for FEA (the structural-check gap). GPL: patterns only |
| [andreahaku/openscad_claude_skill](https://github.com/andreahaku/openscad_claude_skill) | Claude Code OpenSCAD skill: design, preview, iterate, reconstruct from STL, export | Medium | Read the README: quick mode (guess, then list assumptions back; cf. TODO Top 10 #5); modify mode editing an existing STL by booleans; clearances from one measured printer profile; STL -> parametric reconstruction via SVG profiling + SDF optimization with IoU scoring. No license: patterns only |
| [filippofinke/cad-studio](https://github.com/filippofinke/cad-studio) | MIT native macOS studio: Claude Code / Codex + build123d, live viewer, sliders, version history | Low-Medium | Read the README: per-frame collision checks during a physics animation (cousin of `kinematic_check.py`), ISO first-angle technical drawings as multi-page PDF, oriented print-plate `plate.3mf` |
| [gAmUssA/cadquery-skills](https://github.com/gAmUssA/cadquery-skills) | MIT Codex / Claude Code CadQuery skills (planner, codegen, assembly constraints, export, versioning), adapted from shdaifat/cadquery-cad-vscode | Low-Medium | Read the README: planner uses confidence-driven assumptions instead of question loops (TODO Top 10 #5); git design-versioning skill (tagging prints) |
| [almightyshui/Mechanical-AI-Skill](https://github.com/almightyshui/Mechanical-AI-Skill) | MIT engineering-review skill over uploaded STEP assemblies (CAD / FEA / DFM / DFA review, reports) | Low | Read the README: review layer, not generation; nothing concrete beyond the existing implementation audit |
| [dashs20/CRAP](https://github.com/dashs20/CRAP) | build123d cycloidal reducer generator: solver-derived dimensions, full-turn collision check, toleranced STEP / STL | Low-Medium | Read the README: block-source reference for cycloidal drives next to `cq_gears`; no license, so reference only |
| [phillipthelen/awesome-build123d](https://github.com/phillipthelen/awesome-build123d) | CC0 curated list of build123d code and resources | Low | Discovery source for further block candidates and projects |
| G-code viewers and checkers (12 surveyed) | Human review step after headless slicing, ranked by whether they flag dangerous G-code | Medium | **Open:** GcodeGuard `scan` as the safety gate plus the PrusaSlicer G-code Viewer (layer slider and legend, like Orca's Preview tab) for the human reviewer ([details](#g-code-review-after-headless-slicing)) |
| https://github.com/fangzhengfelix9461/Text2CAD-GC | MIT pilot benchmark + RL toolkit: per-seam G0/G1/G2 geometric-continuity analyzer (OCC) over 90 analytic two-surface STEPs, layered reward for PPO/GRPO | Low | Read the README: targets NURBS seam continuity that Chamfer / watertight metrics miss; this skill's box/bracket parts rarely have freeform seams, and the RL side is not applicable |
| https://github.com/shivamrajput-py/Archgen-Text2CAD | Architecture docs for a proprietary 9-agent text -> FreeCAD script system (hybrid RAG, cross-iteration memory, auto 2D drawing, physics report, per-axis quality score) | Low | Read the README: "the production codebase is proprietary", only docs; cross-iteration memory echoes the Text2CAD (MLYengineering) Learning Agent row above |
| https://github.com/WaterXiao-git/text2cad-parametric | Chinese task text -> structured hard constraints (`taskspec.py`) -> one dedicated parametric builder per task (40 builders + generic fallback), Shapely 2D + manifold3d booleans, FDM printability (support-free, stable base) designed in at modeling time | Low-Medium | Read the README: competition-style hand-written builders, not LLM codegen; the "merge boolean tags with numeric limits like 'height at most 90 mm' into hard constraints" step parallels `request_log`. No license |
| https://github.com/CY-HYUN/text2cad-verifier | MIT study: Claude writes CadQuery for the public Text2CAD-Bench preview (Message Batches API); execution verifier (AST allow-list, `BRepCheck`, volume > 0) + size verifier; measures whether one round of verifier feedback fixes failures | Medium | Read the README: expected bounding box is derived from the text itself, accepted only when two independent readings of the two dataset descriptions agree within 2% / 0.5 mm, then compared with axes sorted -- a cheap, reference-free size check for `evals/` and for under-specified eval cases (TODO Top 10 #10); per-part demo page |
| https://github.com/nohope88/text2cad | Autonomous daily trend -> product pipeline: scans X/HN, proposes 3D-printable products in parallel lanes, blind judges search Amazon/Etsy/Printables to reject anything that already exists, then emits print-ready STEP/STL per part | Low-Medium | Read the README: product ideation is out of scope; transferable bits are blind parallel judging with URL evidence and a `taste.md` / lessons file learned from human rejects. No license |
| https://github.com/jeet18101999/text2cad ([templates](https://github.com/jeet18101999/text2cad/tree/main/text2cad)) | MIT Windows desktop app: local Ollama (qwen3-coder 30B / qwen2.5-coder 7B by hardware) -> CadQuery -> STEP/STL; tested part templates usable without AI, parameter panel | Low-Medium | Read the README and `templates.py`: eight tested CadQuery templates (rectangular plate, L-bracket, flange, stepped shaft, involute spur gear, enclosure, structural section u/angle/t/I, standoff) each with a `describe()` that renders the params back as a canonical text description -- template -> description pairs are a ready source of eval cases with known ground truth; the templates themselves add little over `blocks/` |
| https://github.com/Red-Owl/text2cad | Proof of concept: Grok fills a 1024^3 voxel space to make a printable OBJ | None | Read the README: voxel output, no parametric CAD; nothing to adopt |
| https://github.com/sameerreddy789/Text2Cad | Unattributed copy (not a GitHub fork) of `earthtojake/text-to-cad` (same skill folders, SKILL.md provenance still points upstream) | None | Duplicate of the `earthtojake/text-to-cad` row above. Note: upstream now also has `dfam-check` (fact-only mesh measurement tool, verdicts left to the workflow), `dfm` and `engineering-drawing` skills -- worth a re-read when that row is revisited |
| https://github.com/Bur3d-crack/Text2CAD | 2024 PyTorch skeleton: text -> point cloud model, point cloud -> CadQuery conversion still a TODO | None | Read the README: untrained skeleton; point clouds as the intermediate add nothing for a code-gen skill |
| https://github.com/yinchangguwang/Text2CAD | 2025 OpenAI script (`text2cad.py`, vedo viewer); `zhanx` branch is "Prompt2CAD", a Flask app with a `json_to_stl_converter.py` and committed generated STLs | None | Checked both branches: LLM emits a JSON shape description converted straight to STL, no CAD kernel or validation; nothing to adopt |
| https://github.com/6532123a/Efficient-Text2CAD- | 2024 placeholder repo | None | README is a single line; nothing to evaluate |
| https://github.com/annguyenphanhuu/text2cad | Dockerized text -> FreeCAD service for industrial sheet-metal parts (plates, tubes, bends, enclosures / coffrets) with example spec files | Low | Read the repo tree: `FreeCadUtil` function library per part family plus a `GeometryAnalyzer`; domain (sheet metal, French industrial enclosures) is outside FDM printing. No license |
| https://github.com/tengfeizhang666/text2cad-rag | Derivative of giuliano-t/openAI-to-freeCAD-workflow: pluggable local LLM, Chroma + BGE reranker RAG over a few-shot cookbook, FreeCAD headless run, trimesh validity check (closed, consistent winding, volume > 0) | Low | Read the README: RAG over examples and a trimesh sanity check, both already covered (`reference/`, wrapper `watertight`) |
| https://github.com/Principle-of-Procrastination/text2cad | SOLIDWORKS 2026 C# add-in MVP: server proposes an `ExecutionPlan` (versioned DSL), local client validates strictly, previews, user confirms, bridge creates native features | Low | Read the README: proprietary-CAD bridge; the validate-preview-confirm-execute plan DSL mirrors `BUILD_PLAN.json` approval, nothing new |
| [burr](https://github.com/fraylabs/burr) ([crate](https://crates.io/crates/burr)) | MIT Rust local CAD model browser (STEP / STL / GLB, X-ray view) with a STEP assembly interference check (pass / fail / incomplete) and an optional agent skill; 5 stars | Low | Read the README: viewer plus a tessellated pair-interference check, which `quality_gate.py` and `kinematic_check.py` already cover; it says outright it does not do clearance, wall thickness or exact overlap volume. The `incomplete` outcome (check ran but cannot certify) is the same third state as maxk2222/cadx's UNVERIFIED |
| [mesh2cad](https://github.com/emirmrkaljevic/mesh2cad) | MIT pip package + MCP server (176 stars, active): STL / OBJ / PLY -> primitive fitting (planes, cylinders, spheres, cones, rounds) -> STEP plus CadQuery / OpenSCAD / FreeCAD scripts with named parameters; `mesh2cad edit --set name=value` rewrites the script; all 6 Prusa MK3S printed parts in its test set convert exactly | High | Read the README: the closest ready-made route for reverse-engineering a mesh into a parametric CadQuery script with dimensions as named parameters, which `cq-design:edit` cannot do for an STL today (it takes STEP / BREP only); a generated script is held to a tighter check (deviation <= max(4x tolerance, 0.1 mm), volume error <= 1%) and a poor fit falls back to a faceted solid with the report naming it. Limits: simple plates / brackets / boxes with holes, no organic shapes **Open:** mesh -> primitives import = [#389](https://github.com/crjeder/cq-design/issues/389) (evaluate as an optional dependency before writing our own fitter). |
| [Obico](https://github.com/TheSpaghettiDetective/obico-server) | Self-hostable AI print-failure detection and remote monitoring platform (camera -> spaghetti detector -> pause / notify) | Low | Description only: runs while a print is in progress, past this skill's delivery boundary (same as Kiln); no design-time mechanism to adopt |
| [TheSpaghettiDetective](https://github.com/TheSpaghettiDetective/OctoPrint-TheSpaghettiDetective) | OctoPrint plugin that connects a printer to Obico for failure detection while printing | Low | Description only: physical-world feedback arrives after delivery, so the only loop it could close is a human noting which parts failed -- the "physical record of how printed parts fitted" idea under ColinE0/cad-parts, not a camera integration |
| [Strecs3D](https://github.com/tomohiron907/Strecs3D) | BSD-3-Clause Qt / VTK desktop app (1.1k stars): loads an STL plus a structural-analysis VTU stress field, segments the model by stress threshold, assigns higher infill density to stressed regions, exports a Cura / Bambu Studio 3MF | Medium-High | Read the README: the concrete output path for the infill-by-load-case recommendation (modifier regions with per-region infill density written into the 3MF) that `fem_check.py` could emit from its own stress field instead of only advising; the GUI and VTU input do not transfer. Related to **Open:** infill recommendations by load case = [#386](https://github.com/crjeder/cq-design/issues/386); slicer-specific 3MF structure = [#388](https://github.com/crjeder/cq-design/issues/388) |
| [EFFECT OF INFILL PARAMETERS](https://www.revistadyna.com/Articulos/Ficha.aspx?IdMenu=33094c58-1bb5-4163-8382-a0d0942862d2&Cod=9674) | DYNA journal paper on how infill parameters (density, pattern) relate to printed-part strength | Low-Medium | Description only: measured infill-vs-strength data is a possible source for the knockdown factors in the FEM advisor ([#383](https://github.com/crjeder/cq-design/issues/383), [#382](https://github.com/crjeder/cq-design/issues/382)); a single material / printer study, so a data point rather than a rule |
| [3MF spec](https://3mf.io/spec/) | The 3D Manufacturing Format core specification and extensions (materials, production, slice) | Medium | Reference, not a project: core 3MF has objects and `<build><item>` only, no print plates or multi-color assignment (those are slicer extensions), which is the premise of [#388](https://github.com/crjeder/cq-design/issues/388) and [#435](https://github.com/crjeder/cq-design/issues/435); read the Materials extension before building the multi-material export |
| https://completecalculators.com/calculators/3d-printing/infill-weight-strength-calculator | Infill weight / strength calculator | Low | Duplicate of the same URL listed earlier in this table (Low, weight-estimate formula reference); nothing new |
| https://3dprintcalcs.uk/ | Collection of 3D-printing calculators | Low | Description only: calculators for humans, no mechanism for a code-gen skill
| https://github.com/xiangechen/chili3d | AGPL-3.0 browser CAD (OCCT -> WebAssembly, Three.js) with a built-in LLM assistant that edits the same feature tree and undo stack as the user; `chili3d-mcp` bridge for external agents | Low | Read the README: on-demand skill loading and reference-image-before-geometry gating are already how this skill works; stable face/edge references across rebuilds are a GUI feature-tree concern. AGPL, interactive app |
| https://github.com/neka-nat/cad3dify ([agent3dify](https://github.com/neka-nat/agent3dify)) | MIT: 2D drawing image -> VLM writes CadQuery -> STEP; render the STEP and let a refiner agent compare it with the drawing. Successor agent3dify adds a supervisor, a view-extraction tool (detect a target view, crop it deterministically) and a render-verifier subagent | Medium | Read both READMEs: the closest public match to the drawing-input route (issue #399, #402). Transferable: crop each drawing view before the builder reads it, and a verifier that compares the render against the drawing rather than the plan |
| https://github.com/er-fo/CADAgent | MIT Fusion 360 add-in + self-hosted FastAPI backend that turns requests into tool calls the add-in executes | None | Read the README: proprietary-CAD bridge with auth/quota/deploy infra; nothing to adopt |
| https://github.com/paul356/KiCad-AI-Assistant | MIT KiCad 10 action plugin: in-app LLM chat plus a built-in MCP server over schematic / PCB / DRC / routing tools | Low | Read the README: PCB domain; only relevant if the board-enclosure generator (issue #380) ever reads board outlines and connector positions from a KiCad file instead of a datasheet |
| https://github.com/hireshBrem/cad-ai | Next.js "Cursor for CAD" demo over Zoo's KittyCAD text-to-CAD API (OpenAI + Redis) | None | Read the README: thin wrapper around a hosted model; no license; nothing to adopt |
| [baney75/smoothstone](https://github.com/baney75/smoothstone) | MIT skill + `stone` CLI (OpenSCAD) letting a 1.7B local model make printable parts: the model never writes geometry, it picks a tested recipe and fills in sizes from the request or a picture; every step is kept on disk and every message ends in a `NEXT:` line | Medium | Read the README: `stone status` re-prints request / recipe / sizes / last build so a model that lost its whole context can resume (38/40 correct with memory wiped mid-job, vs 0/15 writing the code itself); blind eval requests written by a fresh agent from the parameter list alone and sealed before the run. Cf. `skill/resume.md` and TODO Top 10 #1 / #4; recipes-only generation is the opposite of this skill's free-form CadQuery |
| [ghbalf/freecad-ai](https://github.com/ghbalf/freecad-ai) | LGPL-2.1 FreeCAD workbench (alpha, 637 stars): chat dock, Plan / Act modes, 50 structured tools, user skills and hooks, 27 LLM providers | Low-Medium | Read the README: `/optimize-skill` runs an iterative test-evaluate-modify loop on skill instructions (cf. the eval harness); keyword / LLM tool reranking to cut prompt tokens. FreeCAD in-app GUI, nothing else to adopt |
| [codeofaxel/Kiln](https://github.com/codeofaxel/Kiln) | AGPL-3.0 MCP server (257 stars) that drives real printers (Bambu, Prusa, Klipper, OctoPrint): design, slice, queue, monitor camera, ship | Low | Read the README: Git-style version history of every design iteration echoes the undo/rollback item; printer control is past this skill's delivery boundary. AGPL: patterns only |
| [EYamanS/chisel](https://github.com/EYamanS/chisel) | MIT MCP server (7 stars): primitives + boolean CSG, four canonical views (front / side / top / iso) returned after every step by a CPU software rasterizer, exports GLB / OBJ | Low | Read the README: the four-view-per-step render is already `preview.py`'s multi-view PNG; mesh export only, no printability checks |
| [NeonGlay/inventor-mcp](https://github.com/NeonGlay/inventor-mcp) | MIT MCP server (53 stars) for Autodesk Inventor via COM: 34 tools, `execute_python`, transactions with rollback | Low | Read the README: every feature op returns a volume / topology delta (`V 23497 (-503 mm3) | F7 E14`) so the agent self-verifies each step (cf. jarvis-onshape-mcp's per-feature delta and the cadgate differential row); Windows + proprietary CAD, not portable |
| [Cai-aa/CAD-Agent-Hub](https://github.com/Cai-aa/CAD-Agent-Hub) | MIT MCP servers and Skills for CATIA, SolidWorks, Siemens NX, EPLAN, Fusion and ANSYS Workbench, plus build123d model examples | Low | Read the README: proprietary-CAD bridges. Only the quality-gated ANSYS structural-analysis Skill touches the structural-check gap, and it needs ANSYS; "a successful API call is not proof the model is correct" repeats the SolidWorks-skill row |
| [anteloc/ldraw-nova](https://github.com/anteloc/ldraw-nova) | AGPL-3.0 agent tooling for generating LEGO (LDraw) models; per-stage timing metrics, "xray" inspection boards, part search by SQL / FTS | None | Read the README: LEGO / LDraw brick domain, not parametric printable parts |
| [leandrodaf/3d-new-era-ai](https://github.com/leandrodaf/3d-new-era-ai) | Rust home-design / floor-plan editor with a built-in MCP server (walls, furniture, lighting checks) | None | Read the README: architecture / interior design, not mechanical parts |
| https://github.com/jingcheng-chen/rhinomcp | Rhino 3D MCP server | None | Description only: proprietary-CAD MCP bridge (see the Proprietary-CAD MCP ecosystem row) |
| https://github.com/spkane/freecad-addon-robust-mcp-server | FreeCAD MCP server + bridge workbench | Low | Description only: FreeCAD MCP bridge; covered by the `neka-nat/freecad-mcp` and `blwfish/freecad-mcp` rows |
| https://github.com/bonninr/freecad_mcp | FreeCAD to Claude / Cursor via MCP | None | Description only: duplicate FreeCAD MCP bridge |
| https://github.com/contextform/freecad-mcp | FreeCAD automation MCP server | None | Description only: duplicate FreeCAD MCP bridge |
| https://github.com/ATOI-Ming/FreeCAD-MCP | FreeCAD plugin with MCP server, GUI panel and client | None | Description only: duplicate FreeCAD MCP bridge |
| https://github.com/Misterbra/fusion360-claude-ultimate | Fusion 360 control from Claude Desktop via MCP | None | Description only: proprietary-CAD MCP bridge |
| https://github.com/jhacksman/OpenSCAD-MCP-Server | OpenSCAD MCP server (prompt -> preview image + 3D file), "Devin's attempt" | Low | Description only: OpenSCAD MCP; this skill avoids MCP and OpenSCAD |
| https://github.com/RobertCoop/openscad-mcp | OpenSCAD modeling and rendering MCP server | Low | Description only: OpenSCAD MCP; nothing beyond the row above |
| https://github.com/pietrobb/Ketchup | Apache-2.0 Rust + OCCT 2D/3D modeler for furniture / timber / CNC: Starlark rule programs, MCP, undoable AI edits, cut lists and drawing sets | Low | Read the README: woodworking / CNC domain with its own kernel; undo-everything AI edits echo the rollback idea already tracked, nothing FDM-specific |
| https://github.com/quintin-lee/SnapSCAD | Photo(s) -> VLM -> JSON spec -> OpenSCAD with compile self-heal, render-vs-photo review loop (3 rounds, regression guard), printability check, STL/3MF/DXF export | Low-Medium | Read the README: the render-vs-source-image review loop with a regression guard is the one idea, relevant to the Picture-to-CAD route (#402); OpenSCAD CSG-primitive output is not portable |
| https://github.com/dbt-ethz/tekto | AI-first browser CAD playground: one function = one interactive sketch app; viewport markup resolved to objects, world coordinates and source lines; headless-Chrome snapshots | Low | Read the README: markup-to-source-line resolution is a nice edit-UX idea but needs a GUI; architecture-teaching focus |
| https://github.com/varun29ankuS/Roshera-CAD | Rust B-Rep kernel exposed to LLM agents; every op returns a ten-part validity certificate (watertight, manifold, self-intersection, feature consistency) | Low-Medium | Read the README: the fail-closed validity certificate per operation parallels `cq_verify.py` + wrapper `watertight`; proprietary-style kernel swap is out of scope |
| https://github.com/bertwinshine/shapebert-mcp | MCP server + Claude skill for FreeCAD: classifies the engineering domain, asks for dimensions it must not guess, runs calculators (gear, sheet metal, weld, fastener, shaft), post-build checks incl. printed-part overhangs; saves corrections as examples | Medium | Read the README: closest in spirit (skill + domain knowledge files + deterministic calculators). Adoptable: calculators as `src/` tools and saving user corrections as reusable examples; FreeCAD backend not portable |
| https://github.com/Rocketmanwookie/FreeCAD-MCP-Workbench | FreeCAD addon + MCP server for live build / inspect / animate / FEA from Claude Code etc. | Low | Read the README: generic FreeCAD bridge; FEA is covered by the existing fem work |
| https://github.com/Atmel2005/CAD-AI-Studio | Windows PySide6 app: LLM calls CAD tools (build123d/OCC engine, FreeCAD, Solid Edge), auto printability check, STL/STEP/3MF, plus SDF organic and photo-to-3D (Stable Fast 3D) | Low | Read the README: tool-calling GUI app; organic/SDF paths out of scope; printability check duplicates the gate |
| https://github.com/JiangNanGenius/floe-agent | Mobile (iOS/iPadOS/Android) agent app with bridge companions | None | Read the README: general-purpose mobile agent, no CAD content |
| https://github.com/PartBuddy/partbuddy | Windows desktop app: AI assistant builds FDM parts step by step in the SolidCraft kernel, editable parameters, pre-slicer ready-to-print check | Low-Medium | Read the README: same goal (print-ready parts, clarifying questions, parameters) on a different kernel and GUI; ready-to-print check duplicates the gate |
| https://github.com/AeroMatrix-M/claire | Proprietary Linux beta: AI parametric build123d CAD with Gmsh meshing, Kratos FEA and optional CFD | None | Read the README: closed source, GUI app; training-data collector in the free tier |
| https://github.com/praditya0830-ai/Idris-ai | Hosted engineering backend: requirements -> scored gearbox variants, assembly/BOM/drawings, 27 benchmarked FEA/modal/thermal solvers | Low | Read the README: gearbox-specific; solver-with-published-benchmark-and-stated-limits discipline is worth echoing for the fem checks, nothing to adopt |
| https://github.com/uriel-lapin/Axiom | Pre-alpha pure-Rust declarative 3D modeling language / kernel (relational constraints, no topological naming problem) | None | Read the README: new kernel and language, pre-alpha, does not run CadQuery |
| https://github.com/KingDragon8/cadwiz | FreeCAD panel for 3D-printer owners: Claude or ChatGPT edits real FreeCAD files, version history with step-back, markup on the model, checks the part against the user's printer | Low-Medium | Read the README: per-printer checks echo `profile.json`; version step-back echoes the undo/rollback idea. FreeCAD-bound |
| https://github.com/Atmel2005/CAD-AI-Studio | Duplicate entry | None | Duplicate -- same project assessed in the row above |
| https://github.com/cadlab-agent-app/ai-cad-v0 | Hugging Face demo: four fixed parametric templates (plate, bushing, bracket, enclosure), STEP/STL download, validity and volume checks | None | Read the README: fixed templates, no AI path in the shipped version |
| https://github.com/dkgv/cadpad | macOS Tauri app for CadQuery projects: assistant, face/edge picking, rebuild, STEP/STL export, MCP for external agents | Low-Medium | Read the README: same CadQuery files as this skill; face/edge picking for referencing geometry in edits is the only idea (cf. Vibe-Cading face naming) |
| https://github.com/barocss/cad | TypeScript CAD system with its own B-rep/NURBS kernel, browser Studio, Viewer, agent tools | None | Read the README: new JS kernel; nothing for a CadQuery skill |
| [PhySpace/SimpleCADAPI](https://github.com/PhySpace/SimpleCADAPI) | Agent-native CAD SDK (own C++ OCC wheel, no CadQuery): functional API, notebook cells re-run by dependency, editor writes clicked selections into the notebook, claims a win over CadQuery on 200 real parts | Medium | Read the README: errors that state the measured numbers and the fix (compare our typed `errors[].hint`); geometry selected by what it *is* with stable refs instead of indices; purchased-part interfaces (real motor mounting holes) inside assemblies. Its benchmark vs CadQuery is worth reading before trusting it |
| [Students-of-Local/smoothstone](https://github.com/Students-of-Local/smoothstone) | Skill + CLI so a 1.7B local model makes printable parts: it picks a tested OpenSCAD recipe and fills sizes, `stone` builds and runs print checks, every step on disk | Medium | Read the README: every message ends with one `NEXT:` line and `stone status` reprints it, so an agent that lost its context resumes (compare `skill/resume.md`); each failing check names the one setting to change; ruler / bank-card scale from a photo (`stone measure`); views from 8 sides + top + bottom. Recipe-only tiers for small models do not apply to Claude |
| [Kemerd/claude-hardware-in-the-loop](https://github.com/Kemerd/claude-hardware-in-the-loop) | Claude Code skill + method for agent-built PCBs (KiCad), CadQuery enclosures and firmware, every claim checked by a gate, evidence in git | Medium | Read the README: CadQuery builders export a `parts.json` with mass / CG per part and "decision renders" with clashes drawn in red; `docs/LESSONS.md` (40 lessons) and `docs/CAD.md` worth a read. KiCad fit JSON -> enclosure is the PCB-enclosure handoff we lack. Licence HIL-ASA-1.0, not OSI: ideas only |
| [andymai/brepjs](https://github.com/andymai/brepjs) | TypeScript B-Rep CAD on OCCT-wasm with a `brep verify` CLI agents run after writing a part; 46/46 gallery parts rebuilt by an agent | Low-Medium | Read the README: the published agent eval (rebuild gallery parts from their descriptions, all must verify) is a cheap regression idea next to `evals/`; sheet-metal unfold to DXF. Different language and kernel binding |
| [rtmandreyev/construct](https://github.com/rtmandreyev/construct) | Agent researches an object into one checked description: named parts at real sizes, joints, and per-dimension provenance (known / measured / guessed) | Low-Medium | Read the README: tagging each dimension with how it is known is the same idea as our explicit / inferred / default spec tracking (see talkcad); scene/world building is out of scope |
| [tangency-labs/solidcraft](https://github.com/tangency-labs/solidcraft) | Open-source parametric CAD app in Rust (sketch + constraints + feature timeline), desktop/web, built-in MCP server | Low | Read the README: a GUI CAD with MCP, not a code-CAD library; PartBuddy (row above) builds on its kernel |
| [Paraxdev/FundaCAD](https://github.com/Paraxdev/FundaCAD) | AGPL parametric CAD app for 3D printing on Open CASCADE (sketch, constrain, STEP/STL/3MF), mid-rewrite | Low | Read the README: GUI app without an agent path; nothing for a script pipeline |
| [jasonsutter87/sketchcraft](https://github.com/jasonsutter87/sketchcraft) | Free SketchUp-style push/pull modeler in Rust with CLI + MCP, "Fix model" and "Print check" (thin walls, overhangs, size) | Low | Read the README: home / furniture modeler; its print check is a subset of `quality_gate.py` |
| [chisomobanzi/Serpentine3D](https://github.com/chisomobanzi/Serpentine3D) | Rhino-style NURBS modeler on OCC with drawing sheets and an assistant that checks the viewport | Low | Read the README: freeform surfacing GUI; hidden-line drawing sheets are the HLR idea already noted under cad-khana |
| [OpenGeometry-io/OpenGeometry](https://github.com/OpenGeometry-io/OpenGeometry) | Rust/WASM B-rep kernel with a TypeScript SDK for Three.js | None | Read the README: new web kernel; nothing for a CadQuery skill |
| [Sandflow-ai/sand3d](https://github.com/Sandflow-ai/sand3d) | Python library over Blender `bpy` for LLM-written 3D programs (profiles, joints, nature forms) | None | Read the README: mesh modelling in Blender, not exact solids |
| [SolidworksMCP-python](https://github.com/andrewbartels1/SolidworksMCP-python), [Autocad-MCP](https://github.com/U-C4N/Autocad-MCP), [sketchup-mcp2](https://github.com/zinin/sketchup-mcp2), [adai-sketchup-skill-mcp](https://github.com/laowang-wy/adai-sketchup-skill-mcp) | MCP bridges to proprietary CAD (SolidWorks, AutoCAD, SketchUp) | None | Description / README only: proprietary-CAD MCP bridges, like the Fusion 360 rows |
| [OmniCAD-Skill](https://github.com/Haruhi764/OmniCAD-Skill), [daihua-cad](https://github.com/Rain-dust/daihua-cad), [archlang](https://github.com/ChanMeng666/archlang), [opencalque](https://github.com/laurent512/opencalque) | 2D drafting skills / DSLs (DXF/DWG, floor plans) | None | Description / README only: 2D drawings, no solids |
| [pascalorg/editor](https://github.com/pascalorg/editor), [craftbot](https://github.com/lukapiskorec/craftbot), [architectural-concept-design](https://github.com/Mhrnqaruni/ai-agent-skill-architectural-concept-design), [OpenConstructionDesign](https://github.com/datadrivenconstruction/OpenConstructionDesign), [OpenConstructionERP](https://github.com/datadrivenconstruction/OpenConstructionERP), [cad2data-Revit-IFC-DWG](https://github.com/datadrivenconstruction/cad2data-Revit-IFC-DWG), [bldrs-ai/Share](https://github.com/bldrs-ai/Share) | Architecture / BIM / construction tools | None | Description only: AEC domain |
| [DSH-SW-and-CAD](https://github.com/fyjgtddco/DSH-SW-and-CAD) | DeepSeek Harness preset: interview -> SolidWorks model -> FEA -> drawings, gates in Python | None | Read the README: SolidWorks-bound, same gate idea as this skill |
| [google/three-live](https://github.com/google/three-live), [nilres/OpenECraft](https://github.com/nilres/OpenECraft), [microsoft/Resource2Skill](https://github.com/microsoft/Resource2Skill), [KitionAI/kition](https://github.com/KitionAI/kition), [autonomous-ai/openharness](https://github.com/autonomous-ai/openharness), [autonomous-ai/Personal-AI-Computer](https://github.com/autonomous-ai/Personal-AI-Computer), [CanvasAnvil](https://github.com/CodingFeng101/CanvasAnvil), [SageThumbs-2k](https://github.com/LunarWerxs/SageThumbs-2k), [filens](https://github.com/orca-zhang/filens), [IndustrialSoftwareOfQt](https://github.com/czyt1988/IndustrialSoftwareOfQt) | Three.js runtime, electrical CAE, skill distillation, agent harnesses, diagram editor, file viewers, Qt e-book | None | Description only: match "CAD" or "agent" but not mechanical code-CAD |
| [mlightcad/awesome-cad](https://github.com/mlightcad/awesome-cad), [awesome-ai-3d-modeling-robotics](https://github.com/Frank-ZY-Dou/awesome-ai-3d-modeling-robotics), [awesome-multimodal-agentic-coding](https://github.com/jiangjin1999/awesome-multimodal-agentic-coding) | Curated lists | Low | Discovery sources, like awesome-build123d |
| [ColinE0/cad-parts](https://github.com/ColinE0/cad-parts) | Claude Code skill (Windows) for printable CadQuery parts: memory-capped build runner, watertight STL gate, STL must agree with its STEP, every render read | Medium | Read the README: the closest sibling found so far. Worth taking: the STL-vs-STEP agreement check at export, a memory cap on the model subprocess (Windows job object; we only have a timeout), "a part that already printed and fit is never edited in place" (new revision instead), and a physical record of how printed parts actually fitted. https://github.com/ColinE0/cad-parts/blob/main/cad-parts/references/gotchas.md |
| [tamer-afifi/3d-print-design-skill](https://github.com/tamer-afifi/3d-print-design-skill) | Claude skill for functional prints: intake of every hardware interface, numbered caliper measurements (three readings each), fit-test prints first, parametric CadQuery, 3MF with slicer and finishing guides | Medium | Read the README: fit-test coupons printed before the full part, and a measurement protocol with exact definitions (centre-to-centre vs outer edge) and repeated readings, are both missing from Phase 1; per-part finishing guide in the deliverable |
| [idris-botics/stepscribe-cad](https://github.com/idris-botics/stepscribe-cad) | Deterministic offline STEP -> "LLM context pack": exact sizes, holes, patterns, standard parts, assembly relations, labelled images; CLI + MCP | Medium | Read the README: what `cq-design:edit` needs before editing an imported STEP (feature list with hole / pattern recognition instead of raw topology); check its recognisers before writing our own |
| [harisharandangi/textocad](https://github.com/harisharandangi/textocad) | Text -> CadQuery or OpenSCAD+BOSL2 `build(params)` scripts with named dimensions; STEP/STL/GLB/3MF | Low | Read the README: web app; kernel-per-mode routing (OpenSCAD for printing, CadQuery for precision) is a choice we already made the other way |
| [usman7384/scriber](https://github.com/usman7384/scriber) | Offline mechanical design agent: local Qwen writes a typed design IR, a compiler turns it into build123d B-rep, checked and repaired; reports CADGenBench | Low-Medium | Read the README: its CADGenBench numbers are a comparison point for our benchmark runs; the IR-instead-of-code approach suits small models, not Claude |
| [ierehon1905/parcad](https://github.com/ierehon1905/parcad) | JS code-CAD on an exact kernel driven by Claude (hosted MCP): measures sizes and walls, swings hinges through their range, checks a snap latch catches | Low-Medium | Read the README: latch-catch check (does the hook actually engage at the closed pose) goes one step past `kinematic_check`'s collision sweep; eval cases checked against measured geometry |
| [JLay2026/partsmith](https://github.com/JLay2026/partsmith) | build123d behind REST + MCP: render, dimensioned 2D projections, cross-sections, validation, versioning, export | Low-Medium | Read the README: dimensioned orthographic projections (same HLR-drawing gap as cad-khana); per-part version history (same gap as CADForge) |
| [ottonic/cad-mcp-server](https://github.com/ottonic/cad-mcp-server) | MCP server measuring STEP on OCC: sizes, hole/boss diameters, wall thickness, clearance, draft, sections, revision diff | Low-Medium | Read the README: draft-angle check per face is new to us; revision diff parallels `diff_models.py` |
| [luisg0nc/torno](https://github.com/luisg0nc/torno) | Desktop workbench next to Claude Code: live build123d view, user pins notes to faces, agent gets the face ref and measured value | Medium-High | Per-edge fillet and radius diagnosis (`torno_try_fillet`) -> [#456](https://github.com/crjeder/cq-design/issues/456); a source word on every parameter (`assumed:`, `person:`, `datasheet`) -> [#457](https://github.com/crjeder/cq-design/issues/457); trial values without editing the file (`torno_try_params`) -> [#458](https://github.com/crjeder/cq-design/issues/458); exact B-rep face listing and measure (`torno_faces`, `torno_measure`) -> [#459](https://github.com/crjeder/cq-design/issues/459); declarative `checks(p)` re-measured each build -> [#460](https://github.com/crjeder/cq-design/issues/460); silent-failure rules, fit table and tolerance by source -> [#461](https://github.com/crjeder/cq-design/issues/461). Not adopted: point-at-face feedback (needs the GUI), stable face tags, part groups, mesh scan import, shelf. |
| [maxk2222/cadx](https://github.com/maxk2222/cadx) | Local multimodal CAD agent (build123d): holes ray-checked for through-paths, `verify_spec` PASS / FAIL / UNVERIFIED, vision-scored renders | Low-Medium | Read the README: a third "UNVERIFIED" state for spec checks that no measurement covers (our checks are pass/fail only) |
| [kkppshuai-svg/ai-cad](https://github.com/kkppshuai-svg/ai-cad) | Local CadQuery workbench: extracts acceptance criteria from the request, judges them against build geometry as pass / fail / pending, keeps review evidence per revision | Low-Medium | Read the README: acceptance criteria taken from the request, not the plan, is the gap noted under cadgate (auditor never checks `request_log`) |
| [wilsonwaters/3d-printing](https://github.com/wilsonwaters/3d-printing) | OpenSCAD design skill for Claude Code / Cursor etc.: model, renders, build guide, Bambu 3MF per print job with process settings baked in | Low | Read the README: per-job process settings in the 3MF is what our estampo export already does |
| [T-Crypt/replicator](https://github.com/T-Crypt/replicator), [laszapens/Atta](https://github.com/laszapens/Atta), [ThinkArtWork/Print3D](https://github.com/ThinkArtWork/Print3D), [zhicwan/manifold3d-mcp](https://github.com/zhicwan/manifold3d-mcp), [johancoppens/3dcraft](https://github.com/johancoppens/3dcraft), [jangtrinh/design-os-3d-blender](https://github.com/jangtrinh/design-os-3d-blender) | Agent CAD stacks on their own kernel / language (build program, numpy JSON spec, build123d MCP, Manifold TS, command-driven GUI, Blender) | Low | Read the READMEs: each repeats the measure-then-check loop; replicator's measured / inferred / unknown evidence ledger is the same idea as construct |
| [sgenoud/replicad](https://github.com/sgenoud/replicad), [bernhard-42/vscode-ocp-cad-viewer](https://github.com/bernhard-42/vscode-ocp-cad-viewer) | Browser code-CAD library on OCC (used by kernelCAD-web); VS Code viewer for CadQuery / build123d | Low | Description only: no viewer and no JS in this pipeline |
| [vanyu0710/Varen-AI-CAD](https://github.com/vanyu0710/Varen-AI-CAD) | AI CAD assembly agent (build123d/CadQuery), Windows closed beta | None | Read the README: source removed in 2026-10, release portal only |
| [hackerscad](https://github.com/trikko/hackerscad), [ecky](https://github.com/bobishh/ecky), [ryucad](https://github.com/Seiraiyu/ryucad), [opencascade-hs](https://github.com/joe-warren/opencascade-hs), [csgrs](https://github.com/timschmidt/csgrs), [solidfunc](https://github.com/DavidMStraub/solidfunc), [arris](https://github.com/arris-labs/arris), [mnft](https://github.com/nanassound/mnft), [SurfaceCraft](https://github.com/d0pawlus/SurfaceCraft), [open-poly](https://github.com/eitan27/open-poly) | New code-CAD languages, kernels and bindings (Rust, Haskell, Elixir, scan-to-CAD) | None | Description only: does not run CadQuery |
| [DIDSA-CAD](https://github.com/DIDSA-UK/DIDSA-CAD), [JerryblackVe/OmniCAD](https://github.com/JerryblackVe/OmniCAD), [PolyzonMaker](https://github.com/PolyzonOrg/PolyzonMaker), [local-ai-cad-agent](https://github.com/neuronaline/local-ai-cad-agent), [OrcaStudio-Android](https://github.com/BaIanced/OrcaStudio-Android), [3d-fabric](https://github.com/JiamingShi-JsPhys/3d-fabric), [MCP_CREO_MechDog](https://github.com/wudahua/MCP_CREO_MechDog), [Parviz](https://github.com/m-esm/Parviz), [model-hub](https://github.com/aon082910/model-hub) | GUI CAD / slicer apps, a Creo MCP bridge, a robot, a print-file library | None | Description only |
| [Tomsabay/abaqus_agent](https://github.com/Tomsabay/abaqus_agent) | AGPL-3.0 STEP -> Abaqus FEA agent (stress HTML, non-convergence self-healer, safety-factor verdict, MCP); needs a commercial Abaqus licence | Low-Medium | Shows the shape of a source-bound static-FEA step (stress verdict from a STEP), the FEA gap noted under Anvilate and CAD/CAE Copilot; Abaqus + AGPL make it a reference only, an open solver would be the adoptable route |
| [bimwright/ipt-mcp](https://github.com/bimwright/ipt-mcp) | Local .NET MCP gateway for Autodesk Inventor (parts, assemblies, drawings, sheet metal) | None | Proprietary-CAD bridge; see the Proprietary-CAD MCP ecosystem row |
| [eliasaronson/lobole](https://github.com/eliasaronson/lobole) | AGPL-3.0 C++/OCCT parametric CAD app (v0.1) with FEM, CAM, drawings, JSON-RPC + MCP | Low | GUI CAD app; its "checks for 3D printing" and static FEM on the part overlap `quality_gate.py` and the open FEA gap, but nothing adoptable from AGPL C++ |
| [brs077/3dp-mcp-server](https://github.com/brs077/3dp-mcp-server) | MCP server + Claude Code plugin (45 tools, 7 skills): build123d printable models for Bambu / Orca / Prusa, 3MF/STEP/STL out | Medium | Closest functional match among the candidates: measured wall thickness / overhang / bed-fit checks, print-orientation pick, filament / cost / time estimate, threads / fasteners / hinges / snap-fits. Check its bed-fit and estimate code against the open bed-fit item (see augura); its MCP-first design is the opposite of this skill's inline design; license NOASSERTION so reference only |
| [gchen19/AnkusDrive](https://github.com/gchen19/AnkusDrive) | CLI + MCP server turning FreeCAD into a mechanical-design workbench for LLM agents (parametric CAD, drawings, FEM/CFD) | Low | FreeCAD-bound; nothing the CadQuery pipeline can adopt beyond the FEM idea already tracked |
| [RandoTechNerd/BREPcode](https://github.com/RandoTechNerd/BREPcode) | Browser CAD app: OpenSCAD-style language, AI chat, mesh import, drag editing | Low | Browser IDE concerns; nothing actionable for a code-gen skill |
| [feroxes/pytaichenko](https://github.com/feroxes/pytaichenko) | ESP32-S3 AI voice speaker (OpenAI Realtime); 3D-printed case is incidental | None | Not a CAD or printing tool; matched on topic tags only |
| [neoscad/neoscad](https://github.com/neoscad/neoscad) | OpenSCAD-compatible CAD engine for people and AI agents | Low | Different language and kernel (OpenSCAD); no concrete mechanism beyond speed claims |
| [STofone/dsh-cad-studio](https://github.com/STofone/dsh-cad-studio) | CAD Studio for DeepSeek Harness: FreeCAD bridge plus live 3D panel (declarative features, STEP-reference assemblies) | Low | FreeCAD bridge + GUI panel; see DSH-SW-and-CAD (same harness family) |
| [jin-s13/awesome-AI4CAD-hub](https://github.com/jin-s13/awesome-AI4CAD-hub) | Curated hub of AI-for-CAD papers, datasets and tools | Low | Mine it for new survey candidates (datasets, B-Rep generation papers) rather than adopting anything; a list, not a tool |
| [JonasMerrell/cad-rust-app](https://github.com/JonasMerrell/cad-rust-app) | Rust (egui + wgpu, OpenCascade) parametric CAD/CAM app with assemblies, drawings, FEA, PCB | None | Desktop CAD suite in Rust; nothing for a CadQuery code-gen skill |
| [ShawnMarx/BoxInsertDesigner](https://github.com/ShawnMarx/BoxInsertDesigner) | Apache-2.0 agent + SolidCraft app for board-game box inserts: agent picks layout intent, a deterministic packer checks fit / no-support / style guide, Bambu Studio project out | Low-Medium | The split is the transferable part: the agent decides intent, a deterministic packer does the maths and returns structured infeasibility reasons instead of a broken model (cf. the program-vs-prompt rule); per-tray change queue with history. Domain (insert packing) is narrow and tied to SolidCraft |
| [zohebzma2-cmyk/autonomous-mower](https://github.com/zohebzma2-cmyk/autonomous-mower) | Self-driving mower retrofit (RTK GPS, LiDAR, firmware) | None | Robotics project; matched on tags only |
| [darklion84/qymcad-mcp](https://github.com/darklion84/qymcad-mcp) | MCP server building native parametric QymCAD parts headlessly | None | Bespoke CAD format with no kernel we use |
| [dirondin/varstotas](https://github.com/dirondin/varstotas) | Free open-source push/pull direct modeller with real units and scripting (macOS / Windows / Linux) | Low | Interactive direct-modelling GUI; scripting is secondary |
| [kkppshuai-svg/formalatent](https://github.com/kkppshuai-svg/formalatent) | NumPy VAEs for CAD descriptors and similarity search (part of AI-CAD) | Low | Descriptor-based similarity search could back part-script retrieval (cf. CADialogue's macro cache) but needs a trained corpus; see also `kkppshuai-svg/ai-cad` |
| [TheApache142857/Oxyde](https://github.com/TheApache142857/Oxyde) | Open-source parametric 3D CAD application focused on performance | None | GUI CAD app; no AI or printing mechanism described |
| [KD5RYN/b123d-print](https://github.com/KD5RYN/b123d-print) | MIT MCP server (PyPI): photo + caliper readings -> build123d part -> multi-view check -> printability check -> slicer file | Medium | Same intake idea as tamer-afifi/3d-print-design-skill (caliper readings, stand-in of the board so the case is fit-checked); a wall check added after a print broke through a 0.05 mm skin no render showed supports keeping a measured thin-region gate (`--wall-min`) rather than relying on previews; remix of existing designs |
| [wudahua/MCP_CATIA_MechDog](https://github.com/wudahua/MCP_CATIA_MechDog) | MCP driving CATIA V5 over COM: editable native feature tree; every cut reports before/after volume, unmeasurable = UNVERIFIED | None | Proprietary-CAD bridge. The volume-delta-per-cut with an explicit UNVERIFIED state echoes `verify_boolean` and maxk2222/cadx's PASS / FAIL / UNVERIFIED, already covered |
| [jeremylongworth-source/AgentCADCAM](https://github.com/jeremylongworth-source/AgentCADCAM) | MIT vendor-neutral AgentSkills for CAD/CAM review and manufacturing handoff (CNC, FDM, laser) with job context and deterministic routing | Low | Review-only skills; the idea that a changed input invalidates dependent review records and missing evidence is a blocker not a lower score parallels this skill's gate. CNC / laser parts out of scope |
| [mechvane/mechvane](https://github.com/mechvane/mechvane) | Apache-2.0 mechanical-engineering layer for SolidCraft: design checks with cited sources, bolted connections, standard parts, joints that survive edits (`update_links`) | Low-Medium | Design checks that cite their source and bolted-connection sizing are a possible model for cited design rules; joint re-attachment after an edit parallels `placement` repair. Tied to SolidCraft's API |
| [Source-Robotics/PAROL6-Desktop-robot-arm](https://github.com/Source-Robotics/PAROL6-Desktop-robot-arm) | Open-source 3D-printed 6-axis desktop robot arm (STL files, firmware, BOM) | None | A finished hardware project; useful only as a stress-test part set, not a tool |
| [zacharyfmarion/openscad-studio](https://github.com/zacharyfmarion/openscad-studio) | OpenSCAD editor with AI assistance, 2D and 3D designs | Low | OpenSCAD IDE; see synaps-cad and ClawSCAD for the same pattern |
| [springcraft-ai/springrep](https://github.com/springcraft-ai/springrep) | Exact B-rep geometry kernel in Rust | None | Kernel library; this skill sits on OCC |
| [Milkdomeda/ai-mechanical-3dcad-design-agent](https://github.com/Milkdomeda/ai-mechanical-3dcad-design-agent) | Apache-2.0 FreeCAD design agent: requirement clarification, standard-part provenance, deterministic CAD state, validate-and-correct, reusable "Design Lessons"; source-bound static FEA in development | Medium | Design Lessons (durable, user-approved lessons retrieved for later designs) is a concrete persistence idea beyond `request_log`; source-bound static FEA with explicit physical review addresses the FEA gap. FreeCAD GUI MCP backend does not transfer |
| [BaratiLab/mechanical-engineering-skills](https://github.com/BaratiLab/mechanical-engineering-skills) | MIT library of 33 agent skills (design, analysis, manufacturing) with tested scripts that do the numbers; 19 package papers | Low-Medium | The "agent orchestrates, scripts compute, every result carries its check" principle already matches the program-vs-prompt rule; mine its shaft / bolt / beam sizing and print-monitoring scripts for an FEA-lite sizing check or a block candidate |
| [moellere/WireStudio](https://github.com/moellere/WireStudio) | Agent-driven ESP32 / ESP8266 device design (ESPHome, Tasmota, WLED firmware) | None | Firmware / electronics focus; printable enclosure is incidental |
| [ctresb/hardware-design-toolkit](https://github.com/ctresb/hardware-design-toolkit) | MIT Claude Code skills: idea -> real parts, KiCad board, CadQuery / STEP enclosure, collision validation, BOM, ORDER.md | Low-Medium | Design-review loop that attacks its own design and "every rule came from a real mistake" convention file; real-part verification (stock, dimensions) parallels the dimension-research phase. Electronics scope is outside this skill |
| [ciberjohn/Hermes-Skills](https://github.com/ciberjohn/Hermes-Skills) | Skill collection for Hermes Agent: content pipelines, 3D printing / CAD, diagrams, social posting | None | Grab-bag of unrelated skills |
| [tonylook/managents](https://github.com/tonylook/managents) | USB desk display showing what AI coding agents are doing (ESP32 firmware) | None | Agent status gadget; matched on tags only |
| [caid-technologies/Nexus](https://github.com/caid-technologies/Nexus) | Agentic workspace for 3D and CAD | Low | No concrete mechanism described |
| [sergiudanstan/openscad-mcp](https://github.com/sergiudanstan/openscad-mcp) | OpenSCAD MCP server for Claude Code: create, preview, export | Low | Same pattern as jhacksman/OpenSCAD-MCP-Server and ClawSCAD; nothing new |
| [monozukuri-ai/cq-acis](https://github.com/monozukuri-ai/cq-acis) | MIT CadQuery helpers parsing ACIS SAT/SAB into OCC shapes (experimental) | Low | Possible STEP-alternative import path for ACIS-exported parts (SolidWorks / Inventor); unsupported entities fail loudly with diagnostics, which is the right contract for the STEP repair work. No current need |
| [chaudharyvivek1/forge3d](https://github.com/chaudharyvivek1/forge3d) | MCP server + agent skill, six geometry engines, validate / repair / review loop with print-vs-web-vs-game targets, single-file Three.js viewer | Low-Medium | Per-target validation profiles (watertight, mm scale, triangle budget) and the self-contained HTML viewer page are mildly interesting; license NOASSERTION and a multi-engine mesh focus keep it out of the CadQuery pipeline |
| [lachlanchen/AgInTi-LabCanvas](https://github.com/lachlanchen/AgInTi-LabCanvas) | Agentic studio for editable scientific figures, CAD devices, experiment design | None | Scientific-figure tooling; matched on tags only |
| [Tim-byte-dev/Bitgen-Studio](https://github.com/Tim-byte-dev/Bitgen-Studio) | Local AI film and design studio (screenplay, video rendering) | None | Not a CAD tool |
| [Danielloka/tendra-hand](https://github.com/Danielloka/tendra-hand) | Open-source tendon-driven 3D-printed robotic hand (CAD, ESP32 firmware) | None | Finished hardware project, not a tool |
| [voyager67/KINETIQ-Machine-Simulation-Skills](https://github.com/voyager67/KINETIQ-Machine-Simulation-Skills) | 17 offline agent skills for machine simulation and interactive 3D engineering explainers | Low | Kinematic explainer visuals; this skill's `kinematic_check` already sweeps motion, nothing to take |
| [orionsheep/inkwork-mechanical-drawing](https://github.com/orionsheep/inkwork-mechanical-drawing) | Agent skill + engine for line-art mechanical drawings (exploded assemblies, sections, first-angle three-view) | Low-Medium | Hidden-line-removal three-view and section line art is the open HLR drawing gap noted under cad-khana (`preview.py` renders tessellation, not HLR edges); check the engine for a reusable projection step |
| [loumalouomega/KKSS](https://github.com/loumalouomega/KKSS) | Desktop pre/post-processing for Kratos Multiphysics simulations | None | Simulation front end; no relation to printable-part design |
| [kaizensx/form-studio](https://github.com/kaizensx/form-studio) | AGPL-3.0 desktop app + MCP server (52 stars, active): an agent writes parametric build123d on OpenCascade, a feature tree of editable parameters, checks on the solid, STEP / mesh export, releases with hashes | Medium | Read the README: same loop as this pipeline (brief -> feature plan -> kernel -> checks) behind a GUI; briefs whose numbers become requirements are already `acceptance.json`. Worth a look: hashing each released file so a delivery can be verified later. AGPL, so ideas only |
| [mlgitdev/BambuForge](https://github.com/mlgitdev/BambuForge) | Open-source (stars: 1) Gemini-authored build123d suite: prompts or imported 3MF / STL -> support-free, multi-plate, multi-colour (AMS) 3MF / STEP with per-part infill injected | Low-Medium | Read the README: the multi-colour / multi-plate 3MF packaging and per-part infill zones are the output path behind [#388](https://github.com/crjeder/cq-design/issues/388) and [#435](https://github.com/crjeder/cq-design/issues/435), and the infill-per-zone idea under Strecs3D; claims are unverified at 1 star |
| [Hustilin-Y/cad-workshop](https://github.com/Hustilin-Y/cad-workshop) | Build123d / manifold3d workshop repo (0 stars) for a Bambu P2S: Claude Code skill, STL remixing, printability checks, support-free lattices, STEP / STL / 3MF export, tests with build-time budgets | Low-Medium | Read the README: a personal repo using the same skill-plus-checks shape on build123d. Only distinct pieces are STL remixing (covered by `cq-design:edit` for STEP) and wall-clock build budgets asserted in tests |
| [CadQuery/cadquery](https://github.com/CadQuery/cadquery) | The CadQuery library itself (6.2k stars, active): Python parametric CAD scripting on OCCT | High | Dependency, not a peer: every part script runs on it. Track releases (API deprecations, OCP bumps) via the watchlist; nothing to adopt |
| [CadQuery/CQ-editor](https://github.com/CadQuery/CQ-editor) | GUI editor for CadQuery (PyQt, 1.3k stars): script reload, graphical debugger that steps through a script, object-stack inspector, STEP / STL export | Low | Read the README: interactive viewer for humans; the headless preview and `cq_verify.py` cover the agent's needs. The step-through debugger shows the model after each statement, which is the idea behind `cq_debug_helpers`-style checks already adopted |
| [marklkasdorf-del/mold3d](https://github.com/marklkasdorf-del/mold3d) | MIT Claude Code / Codex skill by a teenage maker (1 star): designs a part, checks print and fit, replays a motion test on print-in-place mechanisms (gearbox demo) | Low-Medium | Read the README: print-in-place motion test overlaps `kinematic_check.py`; install is a a curl-pipe-to-shell script script, nothing to copy. Little verifiable detail at 1 star |
| [triluongmh-byte/cadsmith](https://github.com/triluongmh-byte/cadsmith) | CadQuery CLI + Claude-driven studio (0 stars): `build` to STEP / STL / 3MF, `check` thin walls and overhang, `fit` clearance between parts, named Bambu plates in one 3MF | Medium | Read the README: the closest CadQuery peer, with build / check / fit / plate layout as separate commands. Nothing it lists is missing here except named plates inside a single 3MF (see #388); a repo to re-read when it matures |
| [sikandervsn/cuba](https://github.com/sikandervsn/cuba) | Rust parametric CAD on the lite SolidCraft B-rep engine (33 stars): sketches, constraints, sheet metal, assemblies, one MCP server, 28 MB installer | Low | Read the README: a GUI CAD app on an engine already on the watchlist (tangency-labs/solidcraft); no printability gate or part-loop contract to adopt |
| [JohnnyTheTank/openscad-mcp-v2](https://github.com/JohnnyTheTank/openscad-mcp-v2) | MCP server for OpenSCAD (4 stars): checks code, renders images for the agent, shows the part live, versions every edit, exports 3MF; benchmarked against four other CAD MCP servers (build123d, Blender, SolidCraft, forma) on 25 parts with scripts, a Bambu Studio slice and a blind judge | Medium-High | Read the README: the benchmark is the transferable part, a multi-server comparison that uses the slicer and a blind judge as scorers on top of scripted checks, a model for `evals/` beyond chamfer. The server itself is OpenSCAD-specific |
| [TizianoCarpentieri/snapmaker_AI_Agent](https://github.com/TizianoCarpentieri/snapmaker_AI_Agent) | MIT agent toolkit (3 stars) with CLI, deterministic checks, 9 skills and hardware presets for Snapmaker U1, Bambu, Prusa, Creality, Voron and others; photos or millimetre measurements in, verified 3MF out | Low-Medium | Read the README: broad printer-preset coverage, while this skill already pulls machine / process / filament from Orca-family presets via `sync_profile`; photo-to-measurement intake echoes the drawing-input route |
| [Jackfeng-code/mech-cad-skill](https://github.com/Jackfeng-code/mech-cad-skill) | Chinese / English skill (1 star) with six CAD engines, deterministic GB/T and ISO standard-part lookup, STEP / STL static interference, wall and motion audits; blind A/B of a 4-DOF arm with and without the skill (5/19 STLs under 1.2 mm without, 13/13 pass with) | Medium | Read the README: deterministic fastener / bearing standard lookup is the same case as a `blocks` standard-part table, and the A/B with-versus-without-skill run is an eval design worth copying (same prompt, same model, audit every STL with one command) |
| [TheBeckeros/CAD4Ai](https://github.com/TheBeckeros/CAD4Ai) | Interactive CadQuery workbench for Claude Code (1 star): exact B-rep STEP viewer, measuring, sections, parameter sliders, versions, motion, collision / FEM checks, notes that send exact geometry back to the model | Medium | Read the README: a CadQuery peer with a human-in-the-loop viewer; the transferable idea is annotating a picked feature and returning exact geometry (face / edge ids, coordinates) with the note, rather than a screenshot caption. Viewer and sliders do not transfer |
| [TheTsungYing/ai-cad-workshop](https://github.com/TheTsungYing/ai-cad-workshop) | Traditional-Chinese workshop template (0 stars) on top of text-to-cad and build123d: requirements interview into `brief.md` with acceptance criteria, STEP read-back measurement, FDM check, versioned `releases/rNNN` | Low | Read the README: the interview-to-acceptance and measured-release flow is what phases 1 and 4 already do; language localisation is its main difference |
| [rynmccrmck/printable-cad-starter](https://github.com/rynmccrmck/printable-cad-starter) | Agent skill + build123d starter (0 stars) for Snapmaker U1: build checks solids and plate fit, renders previews, exports STEP / STL / geometry 3MF and a toolhead map; calibration in `printer/calibration.toml` | Low | Read the README: personal starter tied to one printer and Apple Silicon; the per-toolhead map is specific to its multi-tool printer |
| [AdditiveCraftsman/additive-cad](https://github.com/AdditiveCraftsman/additive-cad) | Claude skill (0 stars) on build123d: spec-first `assert_spec` on the exported mesh, printability gate, verified ISO threads that pass a helical screw-in test, fit coupons plus a calibrator that turns caliper readings into a per-printer tolerance profile | Medium-High | Read the README: measured clearances instead of guessed ones is the idea to adapt, a coupon part plus a script that writes hole / pin offsets and slip / press / thread clearance into `profile.json`; the screw-in test is also a ready check for thread blocks |
| [build123d/build123d](https://github.com/build123d/build123d) | build123d (4k stars, active): Python BREP CAD on OpenCascade with algebraic and builder modes and typed, stateless geometry classes | Medium | Read the README: the sibling to CadQuery that most peers in this table use; this pipeline stays fluent-CadQuery, so only relevant as a source of ideas (stateless API removes the workplane-drift class of bug the anti-patterns file documents) |
| [jackharvest/shapecraft](https://github.com/jackharvest/shapecraft) | Open-source direct-modelling CAD (188 stars) for macOS, Windows and Linux: sketch, push / pull, round; opens STEP, IGES, STL, OBJ | Low | Read the README: GUI modeller for humans, no scripting or agent surface mentioned; nothing to adopt |
| [richiewillmott/FreeShape](https://github.com/richiewillmott/FreeShape) | Free offline Onshape-style parametric CAD (130 stars) on OpenCascade: part studios, assemblies, drawings with DXF dimensions, sheet metal, ISO threads and a standard parts library | Low | Read the README: a GUI application; its ISO screw / nut / bearing library and real ISO threads are a reference for `blocks` content but it is not a code-first tool |
| [limo-cad/Limo-CAD](https://github.com/limo-cad/Limo-CAD) | Local-first open-source mechanical CAD (38 stars, pre-alpha 0.3.0-rc.3) for parts, assemblies and drawings, by hand or with an AI agent | Low | Read the README: pre-alpha GUI app, agent role is described but not specified; nothing to adopt yet |
| [tamaygz/tg_3d_modelling](https://github.com/tamaygz/tg_3d_modelling) | Parametric OpenSCAD models and shared part library (22 stars) with browser configurators: change settings, preview in 3D, download the STL | Low | Read the README: a model collection with WASM-style configurators, the parameter-slider-to-STL flow `cq-design` serves from `PARAMS`; OpenSCAD blocks are not reusable in CadQuery |
| [cadlesslab/Cadless](https://github.com/cadlesslab/Cadless) | Local-first, bring-your-own-key app (1 star): LLM writes build123d, static validation, sandboxed worker, STEP / STL out; multi-part designs are checked for build-volume fit and overlap and get a measured disassembly order | Medium | Read the README: the measured removal order for multi-part assemblies (which part can leave first, replayed step by step) is a check `write_assembly.py` / `kinematic_check.py` do not produce today; the rest mirrors this pipeline's validate-then-run loop |
| [pamatcad/pamatcad](https://github.com/pamatcad/pamatcad) | Open-source CAD/CAM core (1 star) built for API, scripting and MCP use; documentation sections are still marked TK | Low | Read the README: early skeleton with no components or tests described yet; nothing to adopt |
| [LouisBunt/formwerk](https://github.com/LouisBunt/formwerk) | Vibe-coded (author says so) CAD for 3D printing (0 stars) on OpenCascade: direct modelling, constrained sketches, templates (enclosures, knobs, Gridfinity), MCP / CLI remote control | Low | Read the README: hobby GUI with explicit no-warranty note; Gridfinity templates are already a `blocks` topic |
| [martin-gomola/jumpstart-3d-studio](https://github.com/martin-gomola/jumpstart-3d-studio) | Self-hosted browser CAD editor with a local MCP server (0 stars): agent sends a typed plan, gets a preview with measurements and images, and applies it only when checks pass; STEP / STL / 3MF / drawings out | Low-Medium | Read the README: plan -> preview -> apply-if-checks-pass is the same gate this pipeline puts between plan and part loop; the editor is a browser app on Docker, no transferable code |
| [FreeCAD/FreeCAD](https://github.com/FreeCAD/FreeCAD) | FreeCAD (36k stars): the general-purpose open-source parametric modeller on OpenCASCADE with a Python API | Low | Read the README: a full GUI application; FreeCAD-specific projects further up this table cover whatever is reusable (macros, MCP bridges) |
| [fougue/mayo](https://github.com/fougue/mayo) | Mayo (2.4k stars): Qt + OpenCascade viewer and converter for STEP, IGES, STL and many others, with clip planes, measure and exploded views | Low | Read the README: human viewer / format converter; `preview.py` and the STEP export already cover what the pipeline needs |
| [andymai/occt-wasm](https://github.com/andymai/occt-wasm) | OCCT V8 compiled to WebAssembly (84 stars, ~4.5 MB brotli), TypeScript API, structured `OcctErrorCode` enum; default kernel of brepjs | Low | Read the README: a JS kernel binding for brepjs (already on the watchlist). Typed error codes instead of parsed messages is the same idea as this pipeline's typed `errors` |
| [BreezeCAD/breezecad](https://github.com/BreezeCAD/breezecad) | MPL-2.0 offline parametric CAD (44 stars) in C++20 on OpenCASCADE: sketches, constraints, holes, modelled ISO threads, interference check, STEP / STL export | Low | Read the README: Inventor-style GUI for humans; nothing agent-facing or scriptable to adopt |
| [cheewee2000/cadgang](https://github.com/cheewee2000/cadgang) | Viewer and markup tool (14 stars) for STEP / IGES / STL / 3MF / glTF and more: sections, measure with snaps, markups anchored on the model that Claude Code reads over MCP; newer versions also let Claude author models | Low-Medium | Read the README: the same anchored-annotation idea as CAD4Ai ("the edge I circled" resolves to real geometry), here as a standalone viewer; the authoring path is a node-graph successor, not CadQuery |
| [Labs9119/RazorCAD](https://github.com/Labs9119/RazorCAD) | Windows parametric part modeller (10 stars) with feature tree and sketch constraints on OpenCascade via replicad; built with Claude's help by a mechanical engineer | Low | Read the README: early-stage GUI with CAM / FEA only planned; nothing to adopt |
| [madfam-org/yantra4d](https://github.com/madfam-org/yantra4d) | Web platform for parametric OpenSCAD models (6 stars): `project.json` manifest defines parameters, modes and parts, with server and WASM rendering, STL export and automated verification; also lists CadQuery and SDF kernels | Low-Medium | Read the README: manifest-per-project parameters resemble the `PARAMS` plus `BUILD_PLAN.json` split, though the README itself says parts of its simulation stack are heuristic or mocked, so claims are unverified |
| [Asil2004/MasterCAD-AI](https://github.com/Asil2004/MasterCAD-AI) | Drawing -> parametric 3D (1 star): DXF (no API key) or PDF / image via a vision LLM -> CAD-independent intermediate model (sketches, features, named dimensions) -> CadQuery or SolidWorks; `NAME=value` texts in a DXF become named parameters; DXF-based examples reach identical volumes in both back ends | Medium-High | Read the README: a deterministic DXF -> feature route that needs no LLM, which is the missing half of the drawing-input route ([#399](https://github.com/crjeder/cq-design/issues/399), [#402](https://github.com/crjeder/cq-design/issues/402)); outline extrude / through-cut / revolve only, but worth testing as the first stage before a VLM |
| [benjaminard/layercad](https://github.com/benjaminard/layercad) | Python CAD-for-printing tool (1 star) on build123d: `Params` with min / max / options, browser live preview with generated sliders, face-anchored features (`on(face) * hole(...)`), print checks, multi-colour Bambu 3MF, MCP server | Medium | Read the README: typed parameter declarations (range and allowed values per parameter) and placing features relative to a named face instead of hand-computed positions are the transferable parts, the latter targeting the "invented coordinates" failure; GUI and build123d API do not transfer |
| [himanshusaleria/3d-printing-skills](https://github.com/himanshusaleria/3d-printing-skills) | Six Claude Code skills (0 stars) built from one user's real print log for Bambu A1 / P1S: print-doctor failure diagnosis, pre-print STL check ranking six orientations, Bambu Studio slicing, print journal | Low-Medium | Read the README: failure diagnosis and the journal act after delivery; the "seen on a real print" lesson list (timelapse mimics stringing) is a data source for design-rule notes, the pre-print orientation ranking is already `print_orientation.py` |
| [dcc-mcp/dcc-mcp-openscad](https://github.com/dcc-mcp/dcc-mcp-openscad) | Bounded OpenSCAD CLI adapter in the DCC-MCP catalog (0 stars): inspect modules, validate with structured diagnostics, export STL / 3MF / AMF / OFF, render PNG | Low | Read the README: generated catalog adapter for OpenSCAD; structured diagnostics are what the pipeline has for CadQuery |
| [mst-sg/mst-cad-mcp](https://github.com/mst-sg/mst-cad-mcp) | MIT MCP server (0 stars): offline DXF / STEP inspectors (units, layers, entity counts, schema, solid / face counts) plus a cloud 2D-to-3D conversion and drawing-diff service that needs uploads | Low | Read the README: the offline inspectors are a small STEP / DXF summary, covered by `cq_verify.py` and `measure_stl.py`; the conversion is a hosted service with a no-confidential-files warning |
| [dantinha/text-to-cad](https://github.com/dantinha/text-to-cad) | Browser app (0 stars): Gemini emits a Zod-validated JSON CSG tree (max 200 nodes), manifold-3d in a Web Worker, up to 2 self-repair retries with issue lists, STL / SCAD export | Low | Read the README: structured-IR-instead-of-code approach already covered by the aidl entry; no B-rep, no STEP |
| [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) | Pure-Rust headless polyhedral modelling engine for agents (15.6k stars as shown; ~1.7 MB): `Sculta-Pipe` pipe language, strict manifold CSG, MCP server with a 900-token tool schema; benchmarked against headless Blender on pass rate and tokens | Low-Medium | Read the README: mesh-polyhedral, not B-rep, so no STEP or exact dimensions; the transferable idea is the explicit tool-schema token budget and the benchmark metric (completion tokens per model), echoing the context-economy notes. Star count looks out of proportion to the project, treat the numbers as vendor claims |
| [2968412091-ui/AgentCAD](https://github.com/2968412091-ui/AgentCAD) | MIT Chinese-language CadQuery system (0 stars): requirements -> structured parameters -> CadQuery generation / edits -> sandboxed OCC build -> 10 B-rep / hole-position verification gates, every iteration keeps `model_script.py` and a unified diff, token and cost ledger with a budget breaker | Medium | Read the README: the nearest public CadQuery pipeline with gates; transferable are the per-iteration script diff as audit trail and the hard budget breaker on agent spend (cost is only recorded here, in `build/cost.json`, not enforced) |
| [zoltanf/extrudo](https://github.com/zoltanf/extrudo) | Browser parametric CAD for printing (180 stars): sketches, features, timeline, assemblies with joints, drawings, print info (weight, filament, cost); free, offline-capable | Low | Read the README: a GUI app; print-info panel (weight / filament / cost) is already in `measure_stl.py`'s output |
| [atlemo/SimplMaker](https://github.com/atlemo/SimplMaker) | Free open-source macOS parametric CAD (3 stars) for makers: sketch, extrude, fillet, chamfer with expression-driven parameters | Low | Read the README: small native GUI with no scripting or agent surface; nothing to adopt |
| [atharvaaalok/geometryview](https://github.com/atharvaaalok/geometryview) | STEP / STL viewer (2 stars) for browser, Mac, iPhone and AI apps over MCP, with sections and whole-folder library view | Low | Read the README: viewer for humans and agents; `preview.py` covers the pipeline's rendering |
| [elisaul77/forja](https://github.com/elisaul77/forja) | Docker app (1 star): Claude drives build123d over MCP in a network-less, secret-less sandbox container, live web viewer with markup, history graph of branches, one-click hand-off to OrcaSlicer; 91-part assembly demo | Low-Medium | Read the README: the sandbox-without-network-or-secrets separation is the same trust boundary `run_cadquery_model.py` approximates with a subprocess; the rest is a viewer product |
| [yx-elite/kinemate](https://github.com/yx-elite/kinemate) | Early-development app (1 star): imports a STEP assembly, an agent proposes which parts move, about which axis and how far, an engineer approves each proposal, result plays in a browser; AI proposals not built yet | Low-Medium | Read the README: propose-then-approve for joint axes and ranges is the input `kinematic_check.py` needs from a plan; nothing implemented yet on the AI side |
| [peterisdev42/scad-ai-ide](https://github.com/peterisdev42/scad-ai-ide) | VS Code extension (0 stars) for OpenSCAD: language tooling, 3D preview, parameter customiser, "evidence-aware" CAD verification, agent tools with permission gates; source-first preview | Low | Read the README: OpenSCAD IDE, not a part pipeline; no release yet |
| [sh4d0vyr/openscad-3d-modeler](https://github.com/sh4d0vyr/openscad-3d-modeler) | Windows OpenSCAD "modeler" (118 stars) distributed through a PowerShell installer; the README is a generic description of OpenSCAD itself | None | Read the README: nothing beyond stock OpenSCAD, and the install route is a downloaded script with no verifiable maintainer or licence; not worth running or following |
| [vbleich-lab/WerkFab](https://github.com/vbleich-lab/WerkFab) | Free offline CAD/CAM (15 stars, rc.61) in browser or Windows app: parametric 3D, drawings, CNC milling and turning toolpaths with post-processors | Low | Read the README: CNC toolpath focus, no 3D-printing or agent surface |
| [JonasMerrell/rCAD](https://github.com/JonasMerrell/rCAD) | Rust parametric CAD/CAM desktop app (7 stars) on OpenCascade with part studios, assemblies, drawings, CAM, FEA, PCB, a chat assistant and an `rcad mcp` server | Low | Read the README: all-in-one GUI; OpenCascade in a separate worker process so a failed operation cannot crash the editor is the same isolation `run_cadquery_model.py` has with its subprocess |
| [weeeha/3D-Printing](https://github.com/weeeha/3D-Printing) | Personal model repo (6 stars) for a Bambu P1S: parametric FreeCAD / OpenSCAD sources, Blender sculpture, print-ready `.3mf` in Git LFS, Next.js catalog | Low | Read the README: its recorded decision (the `.3mf` is the deliverable because it keeps AMS slot assignments and per-object settings that STL drops) supports [#388](https://github.com/crjeder/cq-design/issues/388); no code to take |
| [Hunter-124/Chudware](https://github.com/Hunter-124/Chudware) | MIT native C++ parametric CAD (6 stars) on OpenCascade with sketches, feature history, assemblies, drawings, simulation, CAM, an AI copilot and an MCP server | Low | Read the README: GUI product; agents work through the same features users do, which keeps results editable, but no pipeline to adopt |
| [eh-homelab/ScadBuddy](https://github.com/eh-homelab/ScadBuddy) | Self-hosted OpenSCAD customiser (4 stars) for the Bambuddy printer farm: MakerWorld-compatible parameter syntax, named presets that store only changed values, multi-colour 3MF with one object per colour mapped to an extruder, send to print queue | Low-Medium | Read the README: the one-object-per-colour 3MF mapping is the concrete output format behind [#388](https://github.com/crjeder/cq-design/issues/388); presets that store only deviations from defaults are a neat variant-file format. OpenSCAD-only |
| [JonasPedrotti/Blackbyrd3D](https://github.com/JonasPedrotti/Blackbyrd3D) | Open-source NURBS modeller (3 stars) for Rhino users on OpenCASCADE: 200+ Rhino-style commands, drawings, headless batch and MCP driving | Low | Read the README: Rhino-workflow GUI; NURBS surface modelling is outside this skill's prismatic printable parts |
| [hirtanak/simkivo](https://github.com/hirtanak/simkivo) | HPC simulation platform (2 stars, v0.4.2): parametric CAD -> mesh -> OpenFOAM / crash solver on Slurm / PBS, design studies with Bayesian optimisation, LLM assistant plus a benchmark of models against reference solutions | Low | Read the README: cluster-scale CFD / crash studies are far from printable parts; the LLM-against-reference-solution benchmark is a pattern the evals already use |
| [alaskai/InterCraft](https://github.com/alaskai/InterCraft) | Windows desktop viewer (2 stars, v0.1.0, no release) where the model is an ordered list of small build123d snippets rebuilt on every change, driven by chat or MCP | Low | Read the README: one-feature-per-snippet edits are the incremental-append idea from the aidl row; viewer only |
| [manny-dev-neurofieldz/agentcad](https://github.com/manny-dev-neurofieldz/agentcad) | Python CLI (1 star) driving build123d, OpenSCAD and VoxelCAD: write, render, measure, look, revise; every capability ships a policy the agent reads before it acts, with walkthroughs that replay as printed | Medium | Read the README: one CLI over several kernels with a written policy per capability (when to use it, when to stop) is the same split as `skill/phase*.md` read on demand; its "know when it is right" stopping criteria and replayable walkthroughs are worth comparing to this repo's escalation rules |
| [kalmehdar/claude-3d-printing](https://github.com/kalmehdar/claude-3d-printing) | Claude Code setup (1 star) for OpenSCAD with every size as a named number, one print file per colour, mesh checks, slicing via OrcaSlicer CLI presets, Klipper printer control and layer-by-layer monitoring | Low | Read the README: print-time monitoring is past the delivery boundary; per-colour export is the same multi-colour input as the BambuForge and ScadBuddy rows |
| [Pharkie/plynth](https://github.com/Pharkie/plynth) | Viewer (0 stars) built for agents that model in build123d: chat on the left, model on the right, section, explode, exact measure, motion; agent edits the script, model reloads | Low | Read the README: viewer product; its loop starts from caliper readings and photos, the intake this skill's phase 1 already requires |
| [ayenn1214/daedalus](https://github.com/ayenn1214/daedalus) | Windows desktop CAD (0 stars, v3.1.8) on build123d, PySide6 and VTK with a copilot, assemblies, sheet metal, FEA / CFD, CAM, quoting and inventory | Low | Read the README: shop-management suite; scope is far past a printable-part pipeline |
| [BugPersonality/bambu-3d-harness](https://github.com/BugPersonality/bambu-3d-harness) | Russian-language agent pipeline (0 stars) for a Bambu P2S: build123d, manifold3d, topology optimisation, a three-level QA with a critic capped at 3 revision cycles, and print-start tools hidden from the LLM so only a human launches a print after SHA-256 plate verification | Low-Medium | Read the README: the capped critic loop matches this pipeline's escalation limits, and the physical-safety rule (print-start tools not visible to the model, human confirms a plate hash) is worth echoing if a print hand-off is ever added; the rest is printer-specific |
| [qelectrotech/qelectrotech-source-mirror](https://github.com/qelectrotech/qelectrotech-source-mirror) | QElectroTech (674 stars): GPL desktop app for electrical and pneumatic schematics | None | Read the README: schematic drawing, unrelated to 3D parts |
| [kellerlabs/homeracker](https://github.com/kellerlabs/homeracker) | HomeRacker (571 stars): modular 3D-printable rack system with supports, connectors and lock pins; parametric models on GitHub | Low | Read the README: a mature parametric part family (connector and lock-pin tolerances are published as open specs), usable as a source of `blocks` examples rather than a tool |
| [ContributionRich/Narwhal3D](https://github.com/ContributionRich/Narwhal3D) | Free command-driven NURBS CAD (45 stars, 0.4.15) with exact manufacturing geometry, Linux and Windows packages | Low | Read the README: early-preview GUI modeller; nothing agent-facing |
| [BelfrySCAD/BelfrySCAD](https://github.com/BelfrySCAD/BelfrySCAD) | Hybrid OpenSCAD / WYSIWYG CAD (27 stars): drag a gizmo and the source rewrites itself keeping parametric relationships, debugger, customiser | Low | Read the README: source-rewriting-on-drag is an editor feature; OpenSCAD only |
| [iliagrigorevdev/scad-gltf](https://github.com/iliagrigorevdev/scad-gltf) | WASM OpenSCAD fork (1 star) compiling to glTF / GLB with PBR materials, skeletal animation and an MCP server, plus a web IDE | None | Read the README: targets game engines (Godot, Unreal), not printable parts |
| [slashmad/SlashCAD](https://github.com/slashmad/SlashCAD) | Desktop workbench (1 star, 1.1.0) where Claude Code or Codex edits build123d scripts with a live 3D view, section and measure, and a project design-rules panel | Low-Medium | Read the README: project-level design rules that must pass (shown all green) plus previewing a parameter override (`SLIDE = 45`) without editing the file are the two ideas near this pipeline's checks and parameter round-trip; desktop app, build123d |
| [jajmangold/constraint-kit](https://github.com/jajmangold/constraint-kit) | Plain English -> STEP mechanisms (2 stars): the LLM only picks parts, parameters and mates; parametric generators build the B-rep, a deterministic mate kernel seats parts on named joint frames, gear centre distances come from module x teeth, clashes get a bbox prefilter then an exact OCC boolean, mechanisms are solved (Willis equation, SolveSpace), and unbuildable requests are declined | Medium | Read the README: the rule "the model never places a vertex" is the same fix as the planner-invents-coordinates gap, and mates against named joint frames that survive parameter changes are what `interfaces[]` / placement approximate; catalog-based (fixed generators), so it does not generalise to free-form parts |
| [mary-jeon/realcad](https://github.com/mary-jeon/realcad) | Meta-hackathon project (2 stars) with Meta models writing build123d: the engine measures bolt holes against real fasteners, interference, thread engagement, gear meshing, floor thickness, watertightness and tells the model exactly which parameter to change; STEP / STL / 3MF / DXF / BOM | Low-Medium | Read the README: failure -> named parameter correction is this pipeline's typed `errors` with `hint`; measured thread engagement and fastener-hole matching are check ideas for the quality gate. Hackathon demo, one model vendor |
| [rojosinalma/cad-render](https://github.com/rojosinalma/cad-render) | Dockerised HTTP service (1 star): build123d script in, STL / STEP / 3MF / PNG out with `X-Cad-*` headers for volume and bbox, mesh convert / repair, optional Zoo text-to-CAD; distinct CLI exit codes (3 = empty geometry) | Low | Read the README: a service wrapper with the same JSON-facts-plus-exit-codes idea as `run_cadquery_model.py`; no extra check |
| [finddme/sketch-to-cad](https://github.com/finddme/sketch-to-cad) | Agent skill (0 stars) on build123d: hand sketch -> `intake.json` -> asks every missing dimension at once -> `model.json` -> STEP / GLB, drawing, STL / 3MF, offline viewer; every dimension carries an origin (`sketch`, `user`, assumed) and all assumptions are reported | Medium-High | Read the README: dimension provenance (read / told / assumed) with all open questions asked in one round is the discipline the planner-drops-request-dims gap needs; `request_log` records the request but not per-dimension origin, worth adding to the plan |
| [forgent3d/forgent3d-skills](https://github.com/forgent3d/forgent3d-skills) | Agent skill (10 stars) for the Forgent3D hosted service: build123d or OpenSCAD route, built and measured on a bundled WASM engine, hand-off as an editable link | Low | Read the README: a skill front-end for a hosted product; depends on its CLI, nothing portable |
| [asbis/ShapeItUp](https://github.com/asbis/ShapeItUp) | MCP server (6 stars) for Replicad / OpenCascade in WASM: agents write TypeScript `.shape.ts`, check renders, export STEP / STL / 3MF, headless in CI or browser | Low | Read the README: TypeScript kernel route, no printability gate described |
| [XiLaoTr/third-wheel](https://github.com/XiLaoTr/third-wheel) | Desktop annotation app (2 stars, v0.2): open a STEP / STL / 3MF, paint or select faces and edges, comment, and the agent reads exactly which faces and edges were marked; no CAD inside, notes saved beside the file | Medium | Read the README: the dedicated version of anchored markup, and the one that matches this pipeline's shape (agent edits code, user points at geometry); the transferable piece is the marks-to-face/edge-ids contract the agent receives, usable to resolve "the left edge" in user feedback at the escalation checkpoint |
| [ABDELLK-ai/3d-CAD-IA](https://github.com/ABDELLK-ai/3d-CAD-IA) | French web app (1 star): Gemini writes CadQuery, live code editor, Three.js viewer, mass estimates per material, STEP / STL export | Low | Read the README: single-shot generation app; estimates mass and centre of gravity, which `measure_stl.py` has |
| [ChristianNHill/cadclamp](https://github.com/ChristianNHill/cadclamp) | Benchmark (1 star) scoring AI-generated CAD (build123d, CadQuery, FreeCAD, OpenSCAD, Blender, Rhino, Fusion) on printability: wall thickness, overhang, bed stability, watertightness and spec dimensions, with a live leaderboard; an example valid watertight bracket scored 0.176 | Medium-High | Read the README: the only benchmark found that grades the solid on FDM printability rather than on code execution or reference shape; its prompts with real dimensions and declared process are a candidate case source for `evals/cases/`, and its printability checks can cross-validate `quality_gate.py` thresholds |
| [BelyaevAD/enclosure-fab](https://github.com/BelyaevAD/enclosure-fab) | YAML-spec printable parts (1 star) with eight CadQuery templates, an agent skill and MCP server: `preview` writes `PREVIEW-*` files while sizes are guesses, `print` writes files only after every fit-critical size is confirmed by a person and keep-out volumes are clear | Medium | Read the README: marking deliverables as PREVIEW until guessed dimensions are confirmed is a cheap guard against a printed wrong size, and fits the "assumed" state under the sketch-to-cad row; template-based so the geometry does not transfer |
| [aeshef/bambu-pipe](https://github.com/aeshef/bambu-pipe) | CadQuery workbench for coding agents (1 star): parametric Python, STEP / STL, geometry checks independent of the agent's prose, visual review tied to the exact build, a seeded missing-hole control in the demo; optional Bambu printing | Medium | Read the README: the seeded-defect control (deliberately remove a feature and show the check catches it) is a way to test the auditor and quality gate, and binding a review to a build hash stops stale approvals; otherwise the same loop as this skill |
| [serdarvaran/datumsmith](https://github.com/serdarvaran/datumsmith) | Commercial CadQuery skill (1 star) sold on Agensi: every design rule cites a source (ISO 273 clearances, CNC Kitchen insert holes), `check_features` measures holes / bosses / cut-outs on the STEP against a contract, DFM rules for FDM, resin, CNC and moulding, ISO 286 fits, ISO drawings | Medium-High | Read the README: the closest peer in method (plan contract -> measure the STEP -> block delivery); the difference worth taking is citing a source for each rule value so `reference/` limits can be audited, and process-specific rule sets beyond FDM. Sold product, so README claims only |
| [which-newton/ai-text-to-cad](https://github.com/which-newton/ai-text-to-cad) | Toolkit (1 star) with a paste-this-prompt setup, build editable CAD, fit check, STEP / STL export; no-CAD-experience audience | Low-Medium | Read the README: setup-by-agent prompt is a distribution trick (`init` covers it); little verifiable beyond the claim list |
| [KvashaIhor/print-studio](https://github.com/KvashaIhor/print-studio) | Claude Code plugin (1 star) for Bambu printers: code-CAD parts, mesh edits, lithophanes and local AI figurines via TRELLIS.2, every model checked, rendered and test-sliced in Bambu Studio before printing | Low-Medium | Read the README: the test-slice step (slice with the printer presets and report time and grams before handing over) is an end-to-end check this pipeline does not run; figurine route is organic mesh, out of scope |
| [3d3dcanada/forma](https://github.com/3d3dcanada/forma) | Local parametric B-rep modeller (2 stars) with text-to-CAD via build123d, lint, minimum wall, support-free orientation, drawings, MCP server; benchmarked in the OpenSCAD MCP v2 row | Low | Read the README: GUI product on build123d with the usual checks; nothing the pipeline lacks |
| [tyhinv/replacement-part-cad](https://github.com/tyhinv/replacement-part-cad) | Claude skill (0 stars): measurements / photos -> 2D drawing marked measured vs assumed, agreed with the user before 3D -> CadQuery with `params.json` (fit tolerances separate from nominals) -> STEP / STL / 3MF; fit-ladder coupons, FDM rules, two-colour AMS project, independent sub-agent audit before delivery | Medium-High | Read the README: drawing-before-model with explicit measured / assumed marks, a tolerance table kept apart from nominal dimensions, and a printer + material profile with fit ladders are all in this skill's neighbourhood; the replacement-part intake (scan, caliper, photo) is a use case worth a sourcing-triage mode |
| [monish-instinct/words-to-cad](https://github.com/monish-instinct/words-to-cad) | Claude skill (0 stars) on build123d: every number in the request becomes a check; measures hole and boss diameters, ray-cast wall thickness, bed contact; five-direction render with a section, `report.json`; caught slivers, split bodies and punched-through grooves | Medium | Read the README: request numbers -> checks is `acceptance.json`; its examples (24 grip grooves puncturing a skirt, 1 mm rim) are concrete regression cases for the wall and through-hole checks |
| [Alexden28/freecad-parametric-parts](https://github.com/Alexden28/freecad-parametric-parts) | FreeCAD headless generation (0 stars) of NEMA brackets and a PCB-derived enclosure with 130 / 130 checks (topology, features, interference, fasteners, manufacturability), FCStd / STEP / STL and technical drawings | Low | Read the README: FreeCAD-specific; an enclosure generated from a PCB interface description is a template idea, not a pipeline |
| [Mrdifferent2022/dsh-cad-design](https://github.com/Mrdifferent2022/dsh-cad-design) | Tools for the DeepSeek harness (1 star): CadQuery validate / render / export, ezdxf 2D drawings with repairs for common LLM drafting defects, pluggable adapters | Low | Read the README: harness-specific plugin; adapter-by-script-import routing is the only structural idea |
| [StasPotapov/forgeAi3d](https://github.com/StasPotapov/forgeAi3d) | Workspace (1 star) wiring build123d, a fastener library, a printability analyser, renderer and mesh tooling into agent-callable CLIs; a part is one Python file, feedback changes one constant | Low | Read the README: author states it is an assembly of other projects; the printed-it-and-it-was-0.5-mm-small feedback loop (profile constant adjusted) matches the clearance-calibration idea under additive-cad |
| [MundaPlus/printwright](https://github.com/MundaPlus/printwright) | Linux web app (1 star): Claude Code + the text-to-cad plugin designs, OrcaSlicer slices, a bed view shows rulers, time and filament, press Print to send to Klipper via Moonraker | Low | Read the README: a print hand-off front end after delivery; depends on another plugin |
| [pthompson8594/openscad-skill](https://github.com/pthompson8594/openscad-skill) | Claude skill (1 star) for OpenSCAD assemblies from real hardware: one parts table drives every part, pairwise clash and a list of clearances that must stay true, travel check to limits, ISO 273 / 286, laser-cut DXF and bent-sheet STEP, checks use numbers instead of images to save tokens | Medium | Read the README: numbers-not-pictures verification and a persistent "clearances that must stay true" list rechecked each run are the ideas near `quality_gate.py` / `kinematic_check.py`; real-length fastener tables are a `blocks` source. OpenSCAD only |
| [Ramses13th/B-CAD](https://github.com/Ramses13th/B-CAD) | Pre-implementation blueprint (1 star) for B-rep parametric CAD inside Blender; roadmap and architecture only, contributors wanted | Low | Read the README: no code yet; nothing to adopt |
| [okanyyurt/Mesh2Step](https://github.com/okanyyurt/Mesh2Step) | Turkish / English desktop studio (1 star): STL / 3MF / OBJ / PLY -> B-rep STEP with feature-preserving healing, DfAM audit and offline / AI auto-tuning | Low | Read the README: another mesh -> STEP converter, weaker than the primitive-fitting entries (mesh2cad, Untessellator) and with no verification data shown |
| [andrewimm/cli-cad](https://github.com/andrewimm/cli-cad) | Rust CLI + daemon (1 star): agent writes Python, gets exact OCC solids, numeric checks, deterministic headless renders, stress analysis, slicing, STEP / STL / 3MF out; installed by pasting a prompt into the agent | Low-Medium | Read the README: same loop (script, numbers, renders, export) with a built-in stress analysis step comparable to `fem_check.py`; Rust daemon over a unix socket keeps the kernel warm between calls, a latency idea only |
| [JasonLHC/llm-to-cad](https://github.com/JasonLHC/llm-to-cad) | CadQuery build / check CLI (0 stars) with an optional Anthropic-driven `generate`; README states generate was only tested with simulated API replies and that its tapir example fails its slow geometry test | Low | Read the README: plain CadQuery plus FDM checks; the candid status notes are the only distinctive thing |
| [marctheshark3/printables](https://github.com/marctheshark3/printables) | Agent skills (0 stars) for FDM prints: one `PRINT_SPEC.yaml` (dimensions, tolerances, material), VibeCAD or Blender build, one gated STL per body, validation that blocks delivery when the contract or exported geometry fails ("a render is not print approval") | Low-Medium | Read the README: spec file -> build -> contract-checked delivery is `BUILD_PLAN.json` + quality gate again; per-body STL gating is the same as per-part scripts here. Hermes-agent oriented |
| [themacadocious/cad-transmogrifier](https://github.com/themacadocious/cad-transmogrifier) | Linux-friendly mesh -> STEP converter (0 stars, vibe-coded with Claude): detects planes, cylinders, cones, spheres, tori; example 3304 triangles -> 458 faces with screw holes at design radii (1.25 / 2.25 / 2.6 / 3.0 mm) | Medium | Read the README: a second primitive-fitting route for mesh input, beside mesh2cad, with a concrete before / after on a real 3MF case; worth comparing the two on the same STL before wiring either into `cq-design:edit` |
| [dongfeifei341222-droid/aegis-studio](https://github.com/dongfeifei341222-droid/aegis-studio) | Chinese-language CadQuery workbench (0 stars, local alpha): description or reference image -> editable whitelisted operation graph -> confirm plan -> CadQuery build, plus a standard-parts library from cq_warehouse (24 series, 391 sizes) | Low | Read the README: plan-confirm-build matches the phases here and the standard library is built from cq_warehouse, already a dependency; its own notes admit natural-language results and auto-repair are still error-prone |
| [h0witzer/Untessellator](https://github.com/h0witzer/Untessellator) | MIT browser mesh -> STEP converter (26 stars): recovers exact planes, cylinders, cones, spheres, tori (B-splines only as fallback), gallery verified face by face against the original CAD within 1 um; fork origin of CNCKitchen's stlTexturizer | Medium-High | Read the README: the face-by-face check against a known original is a good validation protocol for any mesh -> CAD route, and the free browser engine is the likelier candidate for [#389](https://github.com/crjeder/cq-design/issues/389)-style mesh input than a paid tool; compare against mesh2cad on the same files |
| [skurzynowski/print3d-kit](https://github.com/skurzynowski/print3d-kit) | Claude Code toolkit (13 stars) on build123d: `p3d build` gives STL per part, 3MF, STEP, preview and JSON report; print checks for wall, overhang, bed contact, tipping; parts library with FDM tolerances (teardrop holes, nut traps, heat-set insert holes, snap-fit lid) | Low-Medium | Read the README: close overlap with `blocks` and the quality gate; the tip-over check and per-printer build volume in the report are already covered, so only the tolerance values are worth a side-by-side read |
| [DukeOfCheese/openswx](https://github.com/DukeOfCheese/openswx) | Open-source SolidWorks-style CAD (6 stars) with live multi-user editing, feature locks, and a built-in MCP server; reads SOLIDWORKS, STEP, IGES, Parasolid | Low | Read the README: collaborative GUI CAD, no printable-part pipeline |
| [Lucasfrit/onshape-fsgen](https://github.com/Lucasfrit/onshape-fsgen) | Onshape generator (6 stars): LLM + FeatureScript + local OpenCascade builder creates variables, constrained sketches and features through the Onshape API so the result is an editable feature tree | Low | Read the README: depends on a proprietary cloud CAD; the parametric-variables-first output is the same design principle as `PARAMS` |
| [MeltFlexDevs/techdrawai-skills](https://github.com/MeltFlexDevs/techdrawai-skills) | Skills and plugin (5 stars) for the TechDraw AI hosted service: photo -> dimensioned drawing -> DXF / DWG, `text_to_cad` via build123d with measurement checks; sign-in through a hosted MCP connector | Low | Read the README: a hosted product front end; drawing-from-photo overlaps the drawing-input route but cannot be inspected |
| [BerdalYe/ShaperBuild](https://github.com/BerdalYe/ShaperBuild) | Free open-source 3D CAD (3 stars) for Windows, macOS and Linux with editable history, print checks and an AI assistant (MCP) | Low | Read the README: GUI product with optional cloud sign-in; nothing to adopt |
| [luthaitao/cad-drawing-to-3d](https://github.com/luthaitao/cad-drawing-to-3d) | Chinese pure-Python pipeline (3 stars): PDF / DWG / DXF part drawing -> `plan.json` with an `issues[]` list a human confirms -> GLB / STL / STEP AP214; reads layers, dimension text and title-block scale (1:N), groups projected views, infers extrude / revolve and depth; five-layer B-rep self-check plus independent OCC STEP check | Medium-High | Read the README: a worked design for the drawing-input route: a machine-made plan with an explicit open-issues list the user must close before building, title-block scale taken from the `1:N` entry, and an independent kernel re-read of the exported STEP; pairs with MasterCAD's DXF route |
| [3dprogramin/prompt-to-part](https://github.com/3dprogramin/prompt-to-part) | Photo / description -> parametric model with sliders (2 stars): looks up real product dimensions on the web and records where every number came from, renders and tries the sliders at their limits and does not hand over until those builds pass, mesh checks on export, Bambu Studio project | Medium | Read the README: rebuilding at the parameter extremes before delivery is a check `PARAMS` round-trip does not run (it checks the defaults), and per-number source notes fit `request_log`; figurine route uses Meshy, out of scope |
| [rellytechgame/Reverse3D-tool](https://github.com/rellytechgame/Reverse3D-tool) | Spanish-language MCP toolkit (1 star) for photos / plans / scans -> measured models and OpenSCAD / CadQuery parametric CAD, with token-saving and offline modes; README has an authenticity / authorship section | Low | Read the README: marketing-heavy with a proprietary "core engine"; little verifiable detail on how scans become parametric code |
| [DenislavLitsov/CAD-For-AI](https://github.com/DenislavLitsov/CAD-For-AI) | CAD toolkit and MCP server for AI agents: parametric B-rep and mesh modeling in Python, exact measurements, DFM checks f | Medium-High | Auto-added 2026-12-11; review |
| [ashishexee/chamfer-ai](https://github.com/ashishexee/chamfer-ai) | AI-powered parametric CAD web app. Generates CadQuery Python code from natural language, executes server-side via OpenCA | Medium-High | Auto-added 2026-12-11; review |
| [QymIs-Tech/QymCAD](https://github.com/QymIs-Tech/QymCAD) | Parametric 3D CAD with a real B-rep kernel (OpenCASCADE) | Medium-High | Auto-added 2026-12-11; review |
| [CadQuery/OCP](https://github.com/CadQuery/OCP) |  | Medium-High | Auto-added 2026-12-11; review |
| [ad-si/LuaCAD](https://github.com/ad-si/LuaCAD) | Parametric CAD modeling with Lua | Medium-High | Auto-added 2026-12-11; review |
| [LeoHougaard/demeshify](https://github.com/LeoHougaard/demeshify) | Reconstruct mechanical STL meshes as verified STEP CAD models | Medium | Auto-added 2026-12-11; review |
| [DarthQuintus/ScriptSCAD-Suite](https://github.com/DarthQuintus/ScriptSCAD-Suite) | Parametric 3D CAD (OpenSCAD) and slicer for iPad – runs in Scriptable, offline | Medium-High | Auto-added 2026-12-11; review |
| [yaohuihu2222/quanzhou-cnc-dfm-skill](https://github.com/yaohuihu2222/quanzhou-cnc-dfm-skill) | 铨洲智造 CNC 智能打样可制造性设计 (DFM) AI Agent Skill｜防 NG 设计规则库 + 参数计算器 + STEP 几何自检脚本｜支持 Claude Code / Cursor / Codex / Antigravity  | Medium-High | Auto-added 2026-12-11; review |
| [pxlphase/forgecad](https://github.com/pxlphase/forgecad) | Local-LLM text and multi-view to STEP CAD agent. | Medium-High | Auto-added 2026-12-11; review |
| [AxleKeys/cad-engine](https://github.com/AxleKeys/cad-engine) | Run Axle Keys model code locally: parametric CAD in JavaScript, the same verdict axlekeys.com gives, STEP/STL export. Of | Medium-High | Auto-added 2026-12-11; review |
| [cedhuf/CadPad](https://github.com/cedhuf/CadPad) | Desktop app for build123d code-CAD: Python editor, live 3D preview, one-click send to your slicer | Medium | Auto-added 2026-12-11; review |
| [Artis-98/inventcraft](https://github.com/Artis-98/inventcraft) | Free, open source parametric CAD for makers: constraint sketches, history-based solid modelling on OpenCASCADE, assembli | Medium-High | Auto-added 2026-12-11; review |
| [build123d/nanocct](https://github.com/build123d/nanocct) | Python bindings for Open Cascade with nanobind for the Python 3 stable ABI | Medium | Auto-added 2026-12-11; review |
| [nodemode-dev/formCAD](https://github.com/nodemode-dev/formCAD) | FormCAD - instead of SolidWorks & Rhino: 2D drafting, parametric parts, NURBS surfaces & automation on an OpenCascade en | Medium-High | Auto-added 2026-12-11; review |
| [wilsonchenghy/prometheus-cad-harness](https://github.com/wilsonchenghy/prometheus-cad-harness) | An AI agent that designs real mechanical products in code: build123d programs checked for collisions, motion, torque, st | Medium-High | Auto-added 2026-12-11; review |
| [theosib/print3d-fonts](https://github.com/theosib/print3d-fonts) | 16 font families (144 TrueType fonts) engineered for FDM 3D printing & FreeCAD — 100% FreeCAD B-Rep verified & OrcaSlice | Medium | Auto-added 2026-12-11; review |
| [DU8866-nice/awesome-ai-3d](https://github.com/DU8866-nice/awesome-ai-3d) | AI 做 3D：让 AI 建模、出 CAD、3D 打印、图生 3D、操作 Blender / Unity / Godot 的开源工具大全，每个仓库都做过钓鱼检查 · Awesome tools for making 3D with AI:  | Medium-High | Auto-added 2026-12-11; review |
| [KK4HFJ/partgen](https://github.com/KK4HFJ/partgen) | Describe a part, get a printed part: an AI agent (Claude in n8n) writes the spec for 3D-printable enclosures and mountin | Medium-High | Auto-added 2026-12-11; review |
| [openscad/openscad](https://github.com/openscad/openscad) | OpenSCAD - The Programmers Solid 3D CAD Modeller   | Medium-High | Auto-added 2026-12-11; review |
| [Open-Cascade-SAS/OCCT](https://github.com/Open-Cascade-SAS/OCCT) | OCCT is an open-source software development platform for 3D CAD, CAM, CAE. | Medium-High | Auto-added 2026-12-11; review |
| [earthtojake/step.parts](https://github.com/earthtojake/step.parts) | 12,000+ open source STEP parts for your next CAD project | Medium | Auto-added 2026-12-11; review |
| [andymai/brepkit](https://github.com/andymai/brepkit) | A solid modeling kernel in Rust that compiles to WebAssembly. brepjs can use it in place of OpenCascade. | Medium-High | Auto-added 2026-12-11; review |
| [swperb/anvilcad](https://github.com/swperb/anvilcad) | Free and open source parametric 3D CAD in Rust, with an exact B-rep kernel and SOLIDWORKS-style workflow | Medium-High | Auto-added 2026-12-11; review |
| [jeffbarr/OpenSCADObjects](https://github.com/jeffbarr/OpenSCADObjects) | A collection of hand-crafted OpenSCAD objects suitable for FDM 3D Printing | Medium | Auto-added 2026-12-11; review |
| [SecondMouseAU/OCCTSwift](https://github.com/SecondMouseAU/OCCTSwift) | Swift wrapper for OpenCASCADE Technology (OCCT) - B-Rep solid modeling for iOS/macOS | Medium | Auto-added 2026-12-11; review |
| [Thrivima-Labs/thrivima](https://github.com/Thrivima-Labs/thrivima) | Open-source AI-native parametric 3D CAD for browser & desktop — B-rep modeling, OpenSCAD, assemblies, drawings, CAM, FEA | Medium-High | Auto-added 2026-12-28; review |
| [superGeometry/supergeometry.app](https://github.com/superGeometry/supergeometry.app) | Free browser-based 3D CAD modeler for any device. | Medium-High | Auto-added 2026-12-28; review |
| [SuijiFan/ai-3d-to-cad](https://github.com/SuijiFan/ai-3d-to-cad) | Python tools for AI-generated 3D meshes from Tripo and Meshy. Mesh repair, part separation, joint design, motion and cle | Medium-High | Auto-added 2026-12-28; review |
| [aivrar/rocko-cad-studio](https://github.com/aivrar/rocko-cad-studio) | Code-first parametric mechanical CAD and 3D printing workbench for Agent Rocko with pure-stdlib manifold tessellation, 3 | Medium-High | Auto-added 2026-12-28; review |
| [3dbuilds/3dbuilds](https://github.com/3dbuilds/3dbuilds) | Describe a part, get a 3D model you can resize and print. Open-source core of 3dbuilds.io: parametric generators and a b | Medium | Auto-added 2026-12-28; review |
| [MBMR3DWorks/Cota3D](https://github.com/MBMR3DWorks/Cota3D) | Convert 3D models (STEP, STL, 3MF, OBJ, GLB, KN5) into 1:1 orthographic technical blueprints, exploded BOMs & layered DX | Medium-High | Auto-added 2026-12-28; review |
| [yeicor/OCP.wasm](https://github.com/yeicor/OCP.wasm) | Build123d in the browser! | Medium-High | Auto-added 2026-12-28; review |
| [usagi/usagi.scad](https://github.com/usagi/usagi.scad) | Parametric OpenSCAD library for JIS fasteners, mechanical keyboard stems/keycaps/knobs, and 3D-printer calibration (.3mf | Medium | Auto-added 2026-12-28; review |
| [rrrrrremy/partspec-mcp](https://github.com/rrrrrremy/partspec-mcp) | PartSpec MCP server and agent skill: 13,635 STEP CAD models (1,419 default trusted) and 80 parametric generators for AI  | Medium-High | Auto-added 2026-12-28; review |
| [liuxinlongwa-hue/aicnc-studio](https://github.com/liuxinlongwa-hue/aicnc-studio) | 智铣工坊 AICNC Studio — AI 三轴 CNC 新手编程与工艺审查系统 · AI-powered 3-axis CNC CAM: toolpath, 3D simulation, G-code lint (Mitsubishi  | Medium-High | Auto-added 2026-12-28; review |
| [jacobweinberg-web/Alberti-Alpha](https://github.com/jacobweinberg-web/Alberti-Alpha) | An open-source CAD workshop for you and your AI agent. Build editable parts, check moving assemblies and export STEP and | Medium-High | Auto-added 2026-12-28; review |
| [scottconverse/TinkerQuarry](https://github.com/scottconverse/TinkerQuarry) | Local-first AI CAD workflow for printable objects | Medium-High | Auto-added 2026-12-28; review |
| [falkonda/PartScript](https://github.com/falkonda/PartScript) | A small scripting language for 3D parts that AIs can write in few words. It turns a script into exact solids and writes  | Medium-High | Auto-added 2026-12-28; review |
| [Medvedik-c2/cad-ai-creator](https://github.com/Medvedik-c2/cad-ai-creator) | Параметрический CAD на Python (build123d): 16 калибров-нутромеров Ø15…Ø30 мм, общий соединитель серии «ось-винт + гайка- | Medium-High | Auto-added 2026-12-28; review |
| [Jhonwivk/easy-cad-studio](https://github.com/Jhonwivk/easy-cad-studio) | Local AI-collaborative 3D CAD workbench with sandboxed B-Rep modeling, PBR rendering, evolution video export, and indust | Medium-High | Auto-added 2026-12-28; review |
| [Oighty/ipad-agent-stand](https://github.com/Oighty/ipad-agent-stand) | 3D-printed countertop smart display stand for iPad mini 5 + Cyber Acoustics CA-2885BT speaker bar (build123d CAD, STEP,  | Medium-High | Auto-added 2026-12-28; review |

## Commercial offerings
| Product | What it is | Rating | Ideas worth adapting / status |
|---------|-----------|--------|-------------------------------|
| Tripo AI | Fast AI 3D model generation for concept work | None | Description only: closed mesh generator for concept art, no parametric source |
| 3D AI Studio | Best free AI 3D model generator to start with | None | Description only: closed mesh generator, no parametric source |
| Meshy | The AI 3D model editor that wins on textures | None | Description only: texture-focused mesh generation; nothing for printable parts |
| Sloyd | Parametric 3D model creator for game-ready assets | Low | Description only: parametric generators with sliders is the same idea as `PARAMS`, but for game props, with no print or dimension-accuracy focus |
| 3D Model Maker | Creates 3D model files from a single photo | None | Description only: photo -> mesh, no exact dimensions |
| Rodin | AI 3D model generator with the sharpest geometry | Low | Description only: best-geometry mesh generator; a possible source for the mesh-input route, not for parametric parts |
| Vizcom | Turns hand sketches into 3D models in minutes | None | Description only: industrial-design concept rendering, no CAD output for printing |
| Spline | Generates 3D scenes built for the web | None | Description only: web 3D scenes, not manufacturing |
| [Polycam](https://poly.cam) | Floor plan and room scanning to 3D | Low | Description only: scan source for the mesh-input route, no parametric output |
| [Kaedim](https://www.kaedim3d.com/) | AI 3D model generation with a human quality pass | None | Description only: game-asset meshes, human-in-the-loop service; no parametric source |
| [Hi3D](https://www.hi3d.ai) | Hosted AI 3D generator (name and URL only; no description was given) | None | Not inspected: presumably a mesh generator like the rows above |

## Details

### Integration strategies
Integration strategy per item avoids the native-vs-MCP false binary.
Options, by how much they preserve upstream updates while staying
self-contained and inline (no MCP):
- **reimplement** -- own code; no upstream updates; on-design.
- **pinned dep** -- declare as a uv git/pip dep, call from a thin `src/`
  adapter; updates via `uv lock --upgrade-package` (same as the existing
  `cq-warehouse` dep); self-contained via the committed lock.
- **vendored snapshot** -- copy source into the repo with license + recorded
  upstream SHA + a documented refresh procedure; manual updates.
- **optional external** -- native by default, use the external tool if
  present, degrade with a warning otherwise (same pattern as
  `kinematic_check.py` without `python-fcl`); off the critical path.

### Gear geometry
lwidm/cq_gears -- strategy: optional external -- DONE. Parametric involute
spur/helical gear generator for CadQuery. Fails the license test for pinned
dep / vendored snapshot: upstream declares no license (`license: null`), and
this project is PolyForm Noncommercial, so bundling isn't safe. No gate
check applies either (nothing is installed or called natively to degrade),
so the integration point is the planning prompt: rule 13 in
`prompts/planning.md` tells the LLM to note in `planning_notes` and point to
the repo as a downloadable resource when a design needs gears, instead of
inventing gear geometry from scratch. Also added to the README Prior-art
table.

### Parametric CAD library survey
GitHub survey of reusable OpenSCAD/CadQuery/build123d model libraries (2026-07),
rated for usability as `src/blocks/` additions. Full ratings table in
session history; summary below. Confirms `cq_warehouse` (already a pinned
dep) is the strongest direct-reuse candidate; everything else is
reference-only or needs hand-porting.

#### cq-gridfinity
michaelgale/cq-gridfinity, 200 stars, active -- strategy: reimplement
(blocks) -- pure CadQuery, narrow domain. Teardrop/bridged-hole DFM pattern
already tracked under [Print-friendly parameterizations](#print-friendly-parameterizations);
no separate action beyond that item.

#### vibe-cading
fa-mc/vibe-cading, 5 stars, active -- strategy: reimplement (blocks) --
CadQuery + LLM-agent-oriented typed-parameter part classes (screws, gears,
joints, bearings, heat-set inserts, hinges, standoffs); closest
philosophical match to this skill's block pattern. Low stars/immature --
cherry-pick specific parts as reference when adding new blocks, not a
dependency.

#### cadqueryhelper
medicationforall/cadqueryhelper, 25 stars, active -- strategy: reimplement
(blocks) -- small CadQuery primitive helpers, borrow individual functions if
needed.

#### OpenSCAD libraries (reference only)
BOSL2 (BelfrySCAD/BOSL2, 2252 stars, very active), NopSCADlib
(nophead/NopSCADlib, 1602 stars), MCAD (openscad/MCAD, 681 stars) --
OpenSCAD, not Python; no direct import possible. Reference only for
formulas/dimensions (threading, gears, standard-part sizes) when a new block
needs a formula `cq_warehouse` doesn't cover. No action.

#### bd_warehouse (reference only)
gumyr/bd_warehouse, 96 stars, active -- build123d, not CadQuery; the
actively-maintained successor to `cq_warehouse` with broader
fastener/thread/gear/pipe coverage. Reference only (hand-port on demand)
since the kernel wrapper API doesn't match. No action.

#### cqparts (not adopted)
cqparts/cqparts, 148 stars, unmaintained since 2020 -- wrapper framework,
assembly abstraction conflicts with this skill's direct-Workplane block
pattern. Not adopted.

#### cqterrain
https://github.com/medicationforall/cqterrain: `reference/Block_Sources.md`, rated High usability

#### partcad
`partcad/partcad` (`documentation/related_projects.md`) -- package manager
for hardware/manufacturable products across CAD kernels (CadQuery,
build123d, OpenSCAD). Adoptable: package-manager framing for versioned part
definitions with declared metadata (parallels `blocks/inventory.json`), YAML
assembly format tracking BOM/part relationships, caching rendered models to
speed iteration. Not evaluated for adoption strategy yet (reimplement /
pinned dep / reference-only).

### Print orientation Tweaker-3
One change -- strategy: reimplement. Clean-room native port of the
orientation formulas. Tweaker-3 is GPL-3.0 and this project is PolyForm
Noncommercial; bundling (pinned dep / vendored snapshot) is
license-incompatible, so we reimplement the algorithm (formulas are not
copyrightable) and do NOT copy the GPL code or its verbatim tuned constants
-- derive our own. Touches `print_orientation.py` + `mesh_io.overhang_metrics`,
tested via `test_print_orientation.py`.

### CadQuery authoring guidance
jmwright/cadquery-llm-skill, one change -- strategy: vendored snapshot.
Doc-only; vendoring a doc snapshot is the upstream-recommended usage, so no
design conflict. Record the upstream SHA and refresh periodically. Upgrades
`reference/` and `prompts/part.md`.

Done (change `add-cadquery-anti-patterns`): anti-patterns integrated as
`reference/CadQuery Anti-Patterns.md` (kernel / stateful-context /
API-mechanic tiers, always-injected) plus fluent recipes folded into the
pattern reference and three contradictions reconciled. Free Function API
(`cadquery.func`) content deliberately excluded -- this pipeline is
fluent-only.

### OCC deepcopy crash
`debug/occ-error.md`: rotating certain B-rep solids (seen in
`build/plate.py`, an axle bore spanning an open slot, or a pure-45-deg
pocket ceiling with no flat cap) crashes inside cq_warehouse's
deepcopy-based `Shape.copy()` -> OCC `BinTools` serialization round-trip
(`Standard_Failure: BinTools_SurfaceSet::ReadGeometry: UnExpected
BRep_PointRepresentation = 42`, sometimes flaky). **Fixed** (see DONE.md); original
leads kept for history: replace cq_warehouse's deepcopy copy
with OCC's native `BRepBuilderAPI_Copy`; or make `write_assembly.py` rotate
the trimesh (mesh-based) for print-oriented 3MF objects instead of the
B-rep, sidestepping the deepcopy path entirely (the kinematic-check STLs
already do this).

### cadgate-style gate checks
Strategy: optional external (off the critical path; gate runs natively,
cadgate augments when present). Differential geometry (volume/bbox/wall
delta vs base) reimplemented in `quality_gate.py`; the LLM intent-match is
the part that justifies the optional external path.

### get_parameters
Extract customizable params from a script for parametric re-runs
(CadQuery/cadquery-contrib mcp-server) -- strategy: reimplement (tiny).

### Chamfer-distance metric
DeepCAD evaluation metric: Chamfer distance for golden-mesh regression tests
-- strategy: reimplement (trimesh already computes it). Done: `chamfer_mm`
in `evals/run_evals.py`, matched to golden parts via
`scipy.optimize.linear_sum_assignment` over shape descriptors. See the
[benchmark corpora survey](#benchmark-corpora-survey) for what should feed
it.

### Benchmark corpora survey
`documentation/related_projects.md` text-to-CAD datasets. Of the ~119
surveyed projects, five are actual prompt-to-result *corpora* (not just
technique ideas) that could seed `evals/cases/`. Rated for adoption as a
benchmark below.

#### Text-to-CadQuery corpus
arXiv 2505.06507; rows "Text-to-CadQuery (arXiv 2505.06507 + code)" and
duplicate "Text-to-CadQuery/Text-to-CadQuery" -- **High**. ~170k
text->CadQuery code pairs, native CadQuery format, zero conversion cost --
runs through `run_cadquery_model.py` unmodified. Already the origin of the
`chamfer_mm` idea. Gap: nobody has sampled a subset into `evals/cases/` yet.
Strategy: reimplement a small corpus-import script that filters the 170k
down to this skill's domain (enclosures/brackets/plates/adapters -- not
organic/decorative shapes), executes each script to produce `golden/*.stl`,
and writes `request.md` from the pair's description.

#### WKJBryan/cadquery-library
**High, complementary**. 2600+ native CadQuery examples, hand-curated (vs.
Text-to-CadQuery's auto-generated 170k) -- better signal-to-noise for a
small eval corpus, less coverage. Same import strategy as above; adopt in
full given the smaller size.

#### Text2CAD
SadilKhan/Text2CAD + duplicate Text2CAD (DFKI / NeurIPS) -- **Medium**. Real
multi-level (beginner->expert) text-difficulty annotations that this skill's
own corpus lacks, but the paired geometry is DeepCAD sketch-extrude JSON,
not CadQuery -- needs a converter that doesn't exist today (closest analog,
`convert_build123d.py`, targets a different kernel). Worth the
prompt-difficulty tiers even if the geometry pairs are skipped; blocked on
the converter.

#### DeepCAD (no action)
rundiwu/DeepCAD -- **Low**. Same non-CadQuery format problem as Text2CAD,
without even the text pairing -- it's the substrate Text2CAD is built on,
not independently useful. No action beyond what Text2CAD covers.

#### mecagent-test (no action)
mehsenazizi/mecagent-test-Mehsen-AZIZI -- **Low**. Take-home-exercise scope,
too small to be a corpus; its IOU eval idea duplicates rawwerks/VibeCAD's
(already noted there). No action.

#### Metrics to add
Alongside the existing first-shot pass rate / attempts-to-pass /
`chamfer_mm` / cost-per-part in `evals/run_evals.py`, in priority order:

##### Metric executability pass rate
Fraction of a corpus's scripts that run without error on attempt 1. This is
the metric the Text-to-CadQuery paper itself reports, so it's the natural
apples-to-apples number when citing that corpus. Strategy: reimplement (the
wrapper's `success`/`errors` fields already carry this per attempt; just
aggregate).

##### Metric volumetric IoU
(rawwerks/VibeCAD row) -- add alongside `chamfer_mm`, not instead of it:
Chamfer averages surface distance and can look fine when a small protrusion
or hole is simply missing, which IoU catches directly. Strategy: reimplement
via `trimesh.boolean` intersection/union on the same centered, matched mesh
pairs `run_evals.py` already produces.

##### Metric prompt difficulty
Prompt-difficulty stratification (SadilKhan/Text2CAD's beginner->expert
tiers) -- bucket eval cases by description complexity and report pass
rate/chamfer per tier instead of one flat scorecard, so degradation on terse
vs. detailed requests is visible. Depends on the [Text2CAD](#text2cad) corpus
item above (or hand-tagging the existing/new cases).

##### Metric efficiency
Tool-calls / iterations / wall-clock per case (SmartAI/Chamfer row,
sidbalasubramanian007/Aipex-Lab-Research row) -- `attempts-to-pass` already
exists in `run_evals.py`; add raw tool-call count and wall-clock alongside
cost/part so loop-efficiency regressions (not just correctness regressions)
show up in the scorecard. Superseded/expanded by
[Efficiency telemetry](#efficiency-telemetry) below.

Explicitly not adopted: SmartAI/Chamfer's STEP geometry-kernel-oracle
validity check overlaps what `cq_verify.py`/`script_lint.py` already do at
construction time, so it wouldn't add a new failure class here.

### Market research survey
Recent LLM-CAD / parametric /
FDM-printability projects surveyed 2023-2026. The central finding: LLM-CAD
tools stop at "valid geometry" while printability work (support,
orientation, self-supporting design) lives in separate pipelines -- bridging
them inline is this skill's clearest opening. Items below are the reusable
primitives, not whole-tool adoptions.

#### Diagnostics-as-assertions
cad-khana, FreeCAD-AI -- one change -- strategy: reimplement. cad-khana
(`github.com/cyberchitta/cad-khana`) is a Claude Code skill / build123d
wrapper that emits a structured `diagnostics.json` (overhangs, wall
thickness, clearances, interferences) and turns geometric constraints into
build-failing assertions (`assert_min_wall`, `assert_clearance`,
`assert_no_interference`). This is the closest analog to our gate; extends
`quality_gate.py`.
- geometric constraints as build-failing assertions feeding the structured
  `{source, severity, type, message, hint}` contract the gate already emits
- per-project FDM design-rule file (FreeCAD-AI's `AGENTS.md`/`FREECAD_AI.md`
  pattern, e.g. "min wall 1.2mm, all edges >=0.8mm fillet") consumed by the gate

#### NSV score
Normalized Support Volume score (SEG / ODPO, arXiv 2511.16434) -- one change
-- strategy: reimplement. NSV = support-material volume / model volume: a
scale-invariant printability cost (validated against Cura, Pearson r > 0.85
on 50 Thingi10k models). SEG itself is a diffusion model with no public
code; only the *metric* is reusable. Pairs with the Tweaker-3
print-orientation work ([details](#print-orientation-tweaker-3)) (NSV scores
a given orientation).
- NSV as a quantitative gate score / orientation-selection objective in
  `print_orientation.py` (support volume from the overhang+bed-projection model)

#### Orientation scoring orient-stl
Folds into the Tweaker-3 change -- strategy: reimplement.
`github.com/sameer/orient-stl` finds best FDM orientation via DIRECT global
optimization (sub-second). Overlaps the existing Tweaker-3 item; the
overhang-area + slice-count fitness from the build-orientation research
(genetic-algorithm, connected-components, "Part Orientation Fused Shape
Optimization") is the reusable scoring function.
- overhang-area + slice-count fitness as an alternative/cross-check
  candidate score alongside the Tweaker-3 formulas

#### Iterative visual-feedback repair
CADReasoner, CADCodeVerify -- one change -- strategy: reimplement.
CADReasoner (CVPR 2026) and CADCodeVerify (arXiv 2410.05340) close a render
-> diff -> regenerate loop: render the part, auto-generate validation
questions, answer them against the render, feed discrepancies back. We
already render previews (`preview.py`) and run a bounded `claude -p` fix
loop in the gate; this adds the visual-discrepancy signal to that loop.
- feed multi-view preview renders + auto-generated check questions into the
  gate's correction prompts (currently text-only DFM/geometry findings)

#### Print-friendly parameterizations
cq-gridfinity / Gridfinity practice -- strategy: reimplement (blocks).
`github.com/michaelgale/cq-gridfinity` and the wider Gridfinity ecosystem
encode concrete DFM heuristics: "lite" thin shells for less material,
bridge-over (teardrop) magnet/screw holes, variable wall thickness.
Block-library additions, not a gate change.
- teardrop / bridged horizontal holes in `blocks/connectors.py` +
  `blocks/fasteners.py` so bosses and ports stay self-supporting

#### Verify-against-criteria tool
CadQuery-MCP `verify_cad_query` -- strategy: optional external.
`github.com/rishigundakaram/cadquery-mcp-server` exposes a `verify_cad_query`
validator that checks geometry against natural-language criteria. The LLM
intent-match overlaps the [cadgate-style item](#cadgate-style-gate-checks);
same optional-external rationale (native gate runs without it, augments when
present).

### Intent-recognition survey
`documentation/intent_recognition.md`, surveyed 2026-08, split into three
capabilities: **elicitation** (detect an under-specified request and ask),
**scope classification** (what kind of change is asked for, and what may it
touch), **preservation** (does the delivered geometry still satisfy the
user's own words). The skill does elicitation narrowly (topology +
dimensions, Phase 1 only), records intent well (`request_log`), does no
scope classification, and audits every part against the PLAN rather than the
request -- so a plan that misread the request passes every gate. Items
ordered by value/cost; item 1 is the precondition that makes 2 and 3 cheap.
Prior art: ProCAD (arXiv 2602.03045) clarify-then-generate for
text-to-CadQuery, LLM4CAD-Editor (arXiv 2606.20607) functional/operation/
parameter intent levels, CADDesigner (arXiv 2508.01031) requirement-analysis
stage.

Freeze status (`Feature freeze for V1.0`, 12.08.2026): items 1 and 3 target
logged, reproduced failures (the C5 cradle ping-pong; the audit being blind
to the request) and are arguably defect fixes; 2, 4 and 5 were slated as
features for the next version. **Update 2026-08-29:** item 4 was pulled
forward into V1 anyway (see [Canonical intent restatement](#canonical-intent-restatement))
-- the capture half was cheap (a docs-only Phase 1 addition, no schema or
script change) and closes a real gap in what ships. 2 and 5 remain deferred
to the next version; not decided here.

#### Typed request_log entries
DONE -- `openspec/changes/archive/2026-09-01-typed-request-log/`. `level`
(`functional` | `operation` | `parameter`) and `targets` (part ids + named
features/parameters) are optional fields on `request_log` entries
(`src/build_plan_schema.json`, `openspec/specs/request-log/`), settable via
`log.py request add --level --target` and filterable via `log.py request
search --level --target` (`src/log.py`). `render_prompt.py`'s
`section_cuts` re-keys the Step 3 extra-section tiering off `targets` when
present, falling back to the keyword match only for untyped legacy entries.

The routing rule the label exists for (a `parameter`-level entry may not
silently change a sibling part's independently-typed constant -- the C5 cradle
failure class) is a `quality_gate.py` warning via
`openspec/changes/parameter-entry-routing-check/` (`log.py request add
--snapshot-scripts` baseline + `routing_violation`). It is advisory: promotion to
blocking needs eval evidence.
#### Spec audit ambiguity categories
One change -- strategy: reimplement (ProCAD). Generalize Phase 1's topology-
clarification rule (shape ambiguity only) into an audit over a fixed
category list, and re-run it on mid-build corrections, where ambiguity is
most expensive because parts already exist. ProCAD's contribution is asking
ONLY when necessary -- a rule that fires on every request is worse than
today's; the question budget and the skip-entirely escape hatch (as the
dimension checkpoint already has) are load-bearing. Category-named prompting
beats a bare "ask if unsure" (arXiv 2504.12113).
- categories: topology (exists), missing dimension, conflicting constraint,
  unstated reference frame (the C5 compass-language defect), unstated
  fit/load, part-vs-assembly scope
- one question per ambiguity under a hard budget, keeping the existing named
  either/or discipline -- extends `skill/phase1_requirements.md`, no new phase
- re-audit a mid-build correction before acting on it
  (`skill/phase3_build.md` correction handling)

#### Request-relative acceptance
DONE -- `openspec/changes/archive/2026-09-01-request-relative-acceptance/`.
Both the autonomous implementation audit and the progressive inline
self-review now carry a "Request conformance" question class (group 3 in
`prompts/audit.md`): the approved `intent` (falling back to the
`request_log` `initial` entry) plus every entry scoped to the part via
typed `targets` or a keyword match (`render_prompt.py`'s `scoped_request`),
fed to the reviewer as `REQUEST_TEXT`. A `no` there is `severity: advisory`
-- it does not fail the review or consume a retry -- unless the same
discrepancy also fails a group 1/2 (plan-conformance/universal) question, in
which case it is `severity: blocking` with the request text cited as
supporting evidence. The no-script rule is unchanged: the auditor still
never receives the part script. Promotion of advisory findings to blocking
by default remains eval-gated and has not been done -- that is item 5,
[Under-specified eval cases](#under-specified-eval-cases).

#### Canonical intent restatement
DONE 2026-08-29 -- strategy: reimplement. Merges two standing items ("intent
based prompt reformulation", "regenerate the whole project from scratch with
a new LLM session"): a frame-explicit, user-confirmed restatement of what is
being built, carried forward and updated as corrections land. Also the
natural input to [Request-relative acceptance](#request-relative-acceptance)
and the structural fix for compass-language defects -- restatement forces
the reference frame to be written down instead of assumed.

Shipped as `REQUIREMENTS.md`, a project-root artifact beside `parameters.py`
(resolving the "where it lives" question in favor of a sibling file, not a
plan field): intent, confirmed topology reading, dimensions, fit
requirements, resolved DFM constraints, and open questions/assumptions.
`skill/phase1_requirements.md` writes it at the same checkpoint as
`parameters.py`; `skill/phase2_planning.md` amends it in place if planning
introduces or changes a requirement (bounded role, `planning_notes`-style
current-state-only -- not a changelog). See
`openspec/changes/capture-requirements-spec/` for the proposal and spec
delta.

Deliberately deferred (see that change's `design.md`): no quality-gate
presence check yet (mirrors how `parameters.py`'s own gate check shipped as
a separate follow-up change after the convention existed), and it is not
yet wired into [Request-relative acceptance](#request-relative-acceptance)
or the reference-frame check the compass-language defect needs -- those
still require the auditor to actually read and check against this file,
which is the remaining work under [Intent as invariant](todo-intent.md#intent-as-invariant).

#### Under-specified eval cases
One change -- strategy: reimplement (gating cost). Every case in
`evals/cases/` is well-specified, so none of the above can regress and the
existing scorecard cannot see it. This is the gate on the whole idea, not an
afterthought.
- cases whose `request.md` is deliberately under-specified in each named
  category, scored on whether the right question was asked
- well-specified controls scored on NOT asking -- without them the metric
  rewards asking about everything
- `evals/run_evals.py` scoring + `tests/test_eval_corpus.py`

### SmartAI/Chamfer study
github.com/SmartAI/Chamfer @ a8f1c59, read 2026-08. Chamfer is a TypeScript
CAD agent over a build123d MCP server. Its `benchmarks/` directory is the
interesting part: a four-arm head-to-head (Chamfer v0/v1, Claude Code,
Codex) on a held-out set, same model, same MCP server binary for every arm,
graded by a geometry oracle on the exported STEP. Result: equal correctness
at **5.9x lower cost and 3.2x lower wall-clock than Claude Code** -- 6.5 vs
9.2 agent turns, 2,232 vs 9,849 output tokens, ~53k vs ~433k context tokens
read per run.

The gain is explicitly NOT model, kernel, or a cleverer algorithm. Their own
decomposition (`benchmarks/analysis/v0-weaknesses.md`, 21 graded runs):
**~46% of cost is output tokens** (on the hardest case 55% of those are
hidden reasoning), ~33% cache write, ~21% cache read; latency splits ~68%
LLM / ~32% tool. So the levers are (a) how much context is read per turn,
(b) how many output tokens are emitted, (c) how many tool round-trips happen
at all -- in that order. Verification was measured to be **cheap** (~15% of
cost) and is not a lever.

Negative results from the same study, worth as much as the positives -- do
not repeat them:
- **Global thinking=low**: <20% cost saving, dropped checks on two cases.
  Rejected.
- **"Complexity-scaled" verification** (skip the reconciliation pass on
  simple parts): worse on cost AND correctness than not doing it -- one case
  collapsed to 8/15 with an over-claim. Recorded lesson: "verification is
  not overhead to scale away; on interacting-feature parts it is the
  cheapest part of the run."
- Their pattern card (23 mined idioms) was bundled with the two changes
  above, so its own effect is **unmeasured** -- treat it as untested, not as
  proven.
- Standing method rule they adopted after drifting: one intervention at a
  time, each traced to a weakness observed in real run transcripts,
  pre-registered metric movement per change.

Items below are ordered by value/cost. Item 1 is the precondition: none of
the rest can be shown to work without it. (Their STEP geometry-kernel oracle
stays not-adopted, per the [Benchmark corpora survey](#benchmark-corpora-survey)
above -- `cq_verify.py`/`script_lint.py` already cover that failure class.)

#### Efficiency telemetry
One change -- strategy: reimplement. `build/attempts.jsonl` records
`prompt_chars` and `model` and nothing about what the attempt actually cost.
Chamfer's entire analysis is a decomposition our log cannot produce. This
supersedes and fills in [Metric: efficiency](#metric-efficiency) above (raw
tool-call count + wall-clock); the split below is what made their table
actionable.
- `telemetry.py`: optional `tokens` (`in`/`out`/`cache_read`/`cache_write`),
  `cost_usd`, `wall_ms`, `llm_ms` vs `tool_ms`, `tool_calls`,
  `failed_tool_calls` -- all OPTIONAL, existing logs must stay valid
  (`tests/test_telemetry.py`)
- per-tool table: calls, mean duration, result payload size (chars/image
  tokens) -- their finding was that one tool (`render_view`) was 11.5% of
  suite wall for zero model changes, which is invisible without
  payload/duration per tool
- failed-call retry cost: time from a failed call to the next successful
  attempt (they measured ~6% of suite wall lost to 15 failed calls across
  52% of runs)
- `evals/run_evals.py`: aggregate the above into the scorecard next to
  `first-shot rate` / `attempts-to-pass` / `chamfer_mm`, so a loop-efficiency
  regression is visible without correctness moving

#### Failure-mode mining
One change -- strategy: reimplement. Their single biggest robustness win was
four sentences of environment facts in the system prompt, each traced to a
counted failure (missing `from build123d import *`; calling MCP tool names
inside the sandbox; blocked builtins; wrong `expected` schema). That killed
11 of 15 failed tool calls. Our equivalent facts (what the wrapper injects
on `PYTHONPATH`, that `result` may be a `dict[str, Workplane]`, what
`--deliver` changes about STL paths, which `cq_verify` helpers exist) are
spread across `prompts/part.md` and `skill/phase3_build.md`.
- mine `error_types` frequencies out of accumulated `build/attempts.jsonl`
  logs and rank them -- interventions must be evidence-led, not guessed
- a short "facts about the run environment" block at the top of
  `prompts/part.md`, one line per counted failure class, replacing scattered
  prose
- check each mined class against `script_lint.py` first: anything the
  linter can catch deterministically should NOT become a prompt line

#### Fold verification into build call
One change -- strategy: reimplement. Chamfer's `execute` auto-echoes
volume/bbox/face count, and `find_holes(part)`/`measure(obj)` are callable
**inside** the sandbox -- so the measured hole inventory comes back with the
build, not from a separate round-trip. On the pulley case that was 4 tool
calls vs Claude Code's 9 turns for the same verified part.
`run_cadquery_model.py` already returns `geometry` this way; the per-part
checks are still separate processes, each paying a fresh OCC import.
- emit the measured interface/feature inventory (what
  `feature_presence_check.py` asserts) inside the wrapper's existing JSON
  contract, as an additive key -- one subprocess produces build + measured
  evidence
- same for `edge_treatment_check.py`'s classify pass where it needs the
  same shape
- keep the standalone CLIs (print-pose reruns, tests); the JSON key is the
  fast path

#### One reconciliation pass
One change -- strategy: reimplement. Their v1 rule: verify with measured
evidence in ONE pass -- check every requested dimension, hole count AND
diameter, feature position **from measured coordinates, not from the
variables you set**, then stop; no further rounds unless a mismatch
appears; never claim correctness while a discrepancy is open. Two findings
behind it: positions were recited from input constants in 21/21 runs
(nothing numeric ever checked them), and open-ended self-verification
bloated cost by 21% with no correctness gain.
- a single-pass reconciliation rule in `skill/phase3_build.md`, explicitly
  bounded ("do not loop extra verification rounds unless a mismatch appears")
- "measured, not recited": a part's self-report must quote wrapper/check
  output, never restate its own `PARAMETERS` block
- "no completion claim while a discrepancy is open" as an explicit gate line

#### Render economy
One change -- strategy: reimplement (scoped). Their F5: 18 mandatory
renders, 5.8s and ~1,150 image tokens each, and **zero** model changes ever
followed one -- the largest clean saving they found. Not transferable
wholesale: our previews also feed user checkpoints and the visual-review
agent, which is a real signal, not a ritual. The rule applies only to
agent-internal self-inspection renders.
- make the autonomous part agent's own re-render conditional: render when
  the part has features a bbox/interface inventory cannot confirm, skip when
  it repeats what the measured checks already proved -- user-facing
  checkpoint renders stay mandatory
- count renders and their token cost per part in the
  [efficiency telemetry](#efficiency-telemetry) first; demote nothing until
  the count is measured here rather than borrowed

#### Output-token economy
One change -- strategy: reimplement. Output tokens are ~46% of cost and
dominate serial decode time; Claude Code's 4.4x output ratio maps almost
directly onto the 3.2x wall-clock gap. Their fix is one prompt line: the
final message is assumptions (if any) + one summary line, no
feature-by-feature recap -- the reconciliation pass already proved the
features.
- bound the per-part completion report in `prompts/part.md` /
  `skill/phase3_build.md` (the recap duplicates the plan and the check
  output)
- measure it as its own change -- it is the one v1-eff ingredient not
  implicated in that arm's correctness regression, but it was never
  measured alone either

#### Assumption pinning
One change -- strategy: reimplement. Zero assumption statements in 21/21
runs, while structurally divergent readings shipped silently (bearing bore
along X in two reps, along Y in the third, same prompt). Their v1 line: if a
dimension or placement is underdetermined, choose the standard engineering
reading and state it in one line before building. This is the same defect
class as the C5 compass-language and reference-frame items at the top of
this file, and it is far cheaper than the elicitation machinery in the
intent-recognition section -- it does not ask the user anything, it just
makes the coin-flip reviewable.
- one-line assumption statement before building, wherever a
  frame/axis/facing/datum is underdetermined -- `prompts/part.md` and the
  Phase 3 correction path
- land it as a `request_log` entry so the assumption survives the session
  (ties into [Typed request_log entries](#typed-request_log-entries) above)

#### Warm kernel process
One change -- strategy: reimplement -- needs measurement first. Chamfer
keeps one MCP server alive per conversation (`lifecycle: "keep-alive"`), so
the kernel is imported once and a failed step is fixed by re-running only
the failing snippet. Every `run_cadquery_model.py` invocation pays a fresh
interpreter + OCC import. Their tool timings put `execute` at 1.3s against
`inspect_part` at 2.1s and `render_view` at 5.8s, so process startup is a
real fraction of tool time, and tool time was ~32% of wall.
- measure first: cold OCC import cost per attempt vs. total attempt wall
  ([efficiency telemetry](#efficiency-telemetry))
- only if it pays: a keep-alive worker that re-executes the whole script in
  a warm interpreter -- NOT incremental session state. A fresh namespace per
  run is a correctness property here (the script file is the deliverable
  and must stand alone); their "re-run only the failing snippet" habit
  trades that away and is not adopted
- the same warm process should serve the trimesh/fcl whole-model checks,
  which pay their own import cost per invocation

#### Context-surface audit
Folds into the [context-creep restructure](todo-context-cost.md#context-creep-restructure)
above. Their 8x context gap came from tool schemas and general scaffolding
read every turn: 6 curated tools and a one-screen system prompt vs 59 tool
schemas. Our analog is not tool schemas but phase documents and reference
files -- `skill/phase3_build.md` alone is ~1,090 lines, and
`reference/scripts.md` indexes ~30 scripts of which any one part uses a
handful. This is evidence for the standing context-creep restructure item,
with a measurement attached rather than a feeling.
- measure context tokens read per phase per part
  ([efficiency telemetry](#efficiency-telemetry)) before choosing between
  the three restructure options already listed under `Tasks for next version`
- per-phase curated script/reference subsets, so a part loop does not carry
  the planning and export surface

#### Eval method held-out set
One change -- strategy: reimplement. Every case in `evals/cases/` is public
and readable during skill iteration, so the scorecard cannot distinguish
"the skill got better" from "the skill got tuned to these cases". Chamfer's
protocol: a public dev set for iteration, a git-ignored private test set
read exactly once after a freeze commit, N=3 repetitions, and the success
bar written down BEFORE tuning (theirs: v1 > v0 on correctness, else >= 25%
cost/latency improvement at equal correctness). They then reported honestly
that v1 met neither bar.
- a git-ignored `evals/private/` test set with the same case schema, never
  read during skill development, run at release freezes
- N repetitions per case with per-case variance in the scorecard -- their
  whole "structural divergence" finding came from comparing reps of one
  prompt
- over-claim as a scored metric: the run claims completion while the
  quality gate has open findings (their `detectOverClaim` is a five-line
  check over the final message plus the grade -- we have both)
- write the pass bar into the release checklist before the tuning round,
  not after

### CadAgent token budget management
CadAgent (github.com/SSSSSia/CadAgent), rated **High** in
`documentation/related_projects.md` -- an LLM-agent-powered FreeCAD
workbench. Its token-budget management tracks how much context an agent
turn is about to consume and trims/summarizes proactively, rather than
reacting after hitting a limit. Directly relevant to this skill's
context-heavy part loop (`prompts/part.md`, `skill/phase3_build.md`) --
overlaps the standing [context creep restructure](todo-context-cost.md#context-creep-restructure)
item. CadAgent's Progressive Context Injection (loading reference/script
content incrementally rather than all at once) is the same idea and should
fold into that restructure decision rather than tracked separately.

**Done** (#432, openspec change `part-loop-token-budget`): `src/token_budget.py`
caps and trims the builder prompt and reports per-part spend; progressive injection
covers the builder prompt only.

### CadAgent smart clarification policy
CadAgent, same row. Instead of always stopping to ask when a parameter is
underspecified, auto-assume a reasonable default and state the assumption,
escalating to a question only past some ambiguity threshold. Overlaps
[Spec audit ambiguity categories](#spec-audit-ambiguity-categories) and
[Assumption pinning](#assumption-pinning) -- CadAgent's contribution is the
policy for WHEN to assume vs. ask, which neither of those items currently
decides.

### CadAgent undo/rollback snapshots
CadAgent, same row. Automatic snapshots before each agent-driven edit,
restorable on request -- a simpler cousin of the checkpoint-branching idea
from ClawSCAD/ClawdCAD (`documentation/related_projects.md` rows). Scope
for this skill: snapshot a part script (and its `BUILD_PLAN.json` entry)
before an LLM-initiated correction round, so a bad autonomous edit can be
reverted without re-running the whole part loop. Lighter-weight than full
branching -- no alternate-timeline UI, just "restore last known-good".

### harnesscad pre-kernel verification
ReverseZoom2151/harnesscad, rated **High**. Verifies CAD operations
symbolically before the kernel runs them -- e.g. catching "fillet radius
exceeds half the smallest extent" from the operation's own parameters,
instead of after OCC throws a boolean-failure error. `script_lint.py` is
AST-level and geometry-unaware (it can't relate a fillet radius to an edge
length without evaluating expressions), so this is a genuine gap between
lint and runtime. harnesscad's "measured gate" (certify only when
independent measurement predicates pass) also matches and could sharpen
`cq_verify.py`'s existing assertions. Cross-checking against 13 independent
kernels is explicitly not worth adopting for a single-kernel skill.
- add named, parameter-level pre-flight predicates (fillet/chamfer radius
  vs. edge length, boss diameter vs. wall thickness, etc.) that run before
  the boolean op itself, not just before the whole script -- `cq_verify.py`
  or a new sibling helper

### Text2CAD MLYengineering repair and learning
MLYengineering/Text2CAD, rated **Medium-High**. A 7-stage
Planner/Implementation/Validation/Repair/Execution/Evaluation/Learning
pipeline over FreeCAD, built on the same "LLMs reason, deterministic tools
decide" philosophy as this skill. Two adoptable refinements to
`quality_gate.py`'s fix loop, which today just re-prompts `claude -p` with
the current error list:
- Repair Agent: rule-bound, non-rewrite patches -- constrain the fix prompt
  to emit a scoped diff/patch against the specific failing construct
  instead of license to rewrite the whole script, cutting regression risk
  from unrelated changes
- Learning Agent: cross-attempt failure aggregation -- feed the fix prompt
  a summary of what already failed on prior attempts for this part (today
  each `claude -p` fix call sees only the current error, not the attempt
  history already sitting in `build/attempts.jsonl`), so repeated fixes
  don't re-try the same wrong correction

### augura printability checks
pzfreo/augura, rated **Medium**. Reads the exact BREP (build123d over OCC) instead
of a mesh; `cadquery_adapter.py` shows a CadQuery solid can be shared with build123d
via its `TopoDS_Shape` with no copy. About 1.8k lines, pre-alpha.

Already covered by this skill, usually more thoroughly:
- bridges: augura takes the span as the smaller in-plane bounding-box extent (a
  diagonal slot reads too wide) and requires a descending wall on every edge;
  `mesh_io._is_bridge` measures per-side anchored coverage
- orientation: augura ranks only the 6 axis poses by overhang area;
  `print_orientation.py` enumerates hull facets and has strength/speed modes
- tip-over: same COM-in-support-polygon test as `print_orientation._stability_metrics`
- thin walls: augura ray-samples face centres (+3x3 UV grid on faces > 100 mm2) and
  can miss thin spots; `run_cadquery_model.py`'s local-thickness check is exhaustive
  and separates XY-thin from Z-thin regions

Ported in crjeder/cq-design#255 (advisory only, never blocking):
- brim/lift risk: bed-contact area < 50 mm2 or height / sqrt(contact) > 6
- minimum vertical feature: smallest gap between horizontal face planes below the
  profile's layer height
- estampo export: per-part `enable_support` and `brim_type`

Open:
- bed-fit vs build volume -- `profile.json` has no bed dimensions; add them and
  flag (or rank down, as augura does) poses that overflow

Not adopted: an exact-BREP analysis path. Exact overhang angles would mean a
build123d dependency and a second analysis pipeline for little practical gain over
the mesh path; depending on augura itself is premature while it is pre-alpha.

### G-code review after headless slicing

Goal: a human review step for G-code from a headless slicer. The deciding feature is
flagging G-code that can harm the printer or people nearby, judged on the file alone
(firmware protections such as MAXTEMP and software endstops are out of scope). Surveyed
2026-11-16 from each README; nothing was installed or run.

Rows not marked *added* were the candidates given; rows marked *added* were found by
searching GitHub for G-code viewers, linters, validators and safety checkers. The
review step needs two things: a danger check, and a Preview-style view for the human
(3D toolpaths with a layer slider and a legend, as in Orca's Preview tab). The
"Preview-style view" column records the second; no project offers both.

| Rank | Project | Kind | Danger flagging | Preview-style view | Fit for a headless pipeline | Notes |
|---|---|---|---|---|---|---|
| 1 | [Ri4dH/GcodeGuard](https://github.com/Ri4dH/GcodeGuard) *added* | Checker (Python, MIT) | Best: 21 rules. Over-temperature incl. PTFE limit, heaters left on while idle, cold extrusion, moves out of bounds after `M211 S0`/`G92`, steppers off mid-print, persistent firmware changes (`M500`, `M502`, `SAVE_CONFIG`, SD auto-run files), host shell macros, sabotage (flow cut, temperature drop, skipped layers) | None | `gcodeguard scan --profile <yaml>` exits 2 on a block, SARIF output, `simulate` shows what would physically happen | Per-printer YAML profile with a macro allowlist. Reports 0 blocks on 15 real Prusa/Orca/Cura files. Very new (0 stars, one maintainer): pin a commit |
| 2 | PrusaSlicer G-code Viewer (standalone app shipped with [PrusaSlicer](https://github.com/prusa3d/PrusaSlicer)) *added* | Desktop viewer (AGPL) | None | Yes, the closest match: layer and move sliders, legend by feature type, speed, flow, fan, temperature and more | GUI only; the reviewer opens the file by hand | Same viewer family as Orca's Preview tab (shared `GCodeProcessor` lineage) and the most popular option. Run as a separate app, so AGPL is no concern |
| 3 | [keivanmalhani/gcode-lint](https://github.com/keivanmalhani/gcode-lint) *added* | Checker (Python, stdlib only, MIT) | Partial: temperature range, cold extrusion, build volume; the other 9 of its 12 rules are print quality | None | `--json`, `--fail-on high`, exit codes 0/1/2, printer presets or `--bed WxHxD` | Reads Prusa/Cura/Orca/Bambu headers. Fallback if GcodeGuard does not hold up |
| 4 | [2nugu/gcode-inspector](https://github.com/2nugu/gcode-inspector) | Analyzer with a browser UI (Rust, MIT) | None built in. Its checks are print quality (overhangs, motion planner, extrusion anomalies), but the `Detector` API is made for custom checks; the README example is a nozzle-temperature limit | No. `--serve` shows a findings list next to a G-code text editor (click a finding to jump to its line); `--html` gives a per-layer profile and a 2D bed map of findings. No 3D toolpaths, layer slider or legend | One binary, streams the file, self-contained `--html` report | Optional on top of rank 1 + 2 for jumping from a finding to its line. Its quality checks skip start/end G-code (`;TYPE:Custom`), where dangerous commands sit, so custom detectors must not inherit that exclusion |
| 5 | [sevagjb/PrintView3D](https://github.com/sevagjb/PrintView3D) | Desktop viewer (Python, MIT) | None for G-code. Its "Check" covers meshes (overhangs, thin walls, non-manifold edges) | Yes: layer slider, "show only this layer", toolpaths coloured by feature type | GUI only | Good general viewer (STL/3MF/STEP/G-code, opens files in the slicer); alternative to rank 2 |
| 6 | [remcoder/gcode-preview](https://github.com/remcoder/gcode-preview) *added* | three.js viewer library (TypeScript, MIT, 204 stars) | None | Partly: 3D rendering is built in, the slider and legend are our own code | Embeddable in an HTML review page next to a checker report; streaming, arcs, `;WIDTH:`/`;HEIGHT:` support | Use this instead of rank 2 if the review page should be our own |
| 7 | [twixinator/GCode-Sentinel](https://github.com/twixinator/GCode-Sentinel) *added* | Checker + optimizer (Rust, Apache-2.0) | Weak: out-of-bounds moves, negative coordinates, abnormal retractions; no temperature or firmware checks | None | `--check-only`, JSON report, non-zero exit | JSON schema unstable (0.x). Its optimizer rewrites the file; use check-only |
| 8 | [hudbrog/gCodeViewer](https://github.com/hudbrog/gCodeViewer) (gcode.ws) | Web viewer + analyzer (JS, 443 stars) | None | Yes: layer slider, 2D/3D views, per-layer stats | Docker image or online; manual | Most popular of the candidates; old codebase, license marked NOASSERTION |
| 9 | [Gren-95/gcode-viewer](https://github.com/Gren-95/gcode-viewer) | Desktop viewer (Rust, GPL-3.0) | None (counts tool changes and `M600` pauses) | Yes: top and bottom layer sliders, play button, colour by height, speed, layer, feature type or filament | GUI only, Linux + Vulkan | Nice renderer, but Linux only |
| 10 | [TetherMotion/GCodeFlow](https://github.com/TetherMotion/GCodeFlow) | CNC/printer path viewer + editor (Rust/C++) | None; `verify` only checks expected end positions and point counts | Partly: 3D paths coloured by move type, speed or Z; no layer slider | CLI exists (`verify --format json`) | No license, 0 stars, CNC-oriented: not usable |
| 11 | [rahuling/layerlens](https://github.com/rahuling/layerlens) | Desktop viewer (Rust, MIT) | None planned | Planned (layer slider, colours by feature) | Windows GUI only | "Nothing to download yet" per its README |
| 12 | [PuddingPengChen/G-codeViewer](https://github.com/PuddingPengChen/G-codeViewer) | Desktop viewer (C++) | None | Unknown | None | Last push 2015, one-line README, no license |

Recommendation: run GcodeGuard `scan` as the blocking gate on every sliced file (a
per-printer profile with the start/end macros allowlisted), then the human reviews the
GcodeGuard findings and the file in the PrusaSlicer G-code Viewer, which gives the same
layer slider and legend as Orca's Preview tab. gcode-inspector is optional on top, for
jumping from a finding to its line; a danger rule GcodeGuard lacks can go into a
gcode-inspector `Detector`. GcodeGuard is brand new with one maintainer: pin a commit
and recheck it on the real Orca output for each target printer before relying on it.
