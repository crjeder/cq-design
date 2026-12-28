# Design

## Context

See proposal.md - Why. Facts that shape the approach:

- `write_assembly.load_part_unions(part, parts_by_id, parts_dir, print_rotate)` returns a part's finished solids in build pose, handles `copy_of` parts, and passes the print pose to scripts that use `print_up()`. `deliverables.py` gets its geometry from the same function.
- `placement.apply_cq` and `placement.transform_point` apply the same `rotate` list to a solid and to a point.
- `exporters.export_loaded(result, stem, formats, dir)` writes a solid in any of the profile's `preferred_format` values.
- `build/orientations.json` holds the accepted `rotate` per union, with an optional `source_script_hash` that `freshness.is_stale` checks.
- `build/<union_id>.quality_gate.json` holds `print_recipe.estimated_weight_g`, the solid weight of the whole part. `print_recipe` is null when the gate failed. `estimated_print_time_s` is there only if orientation ran with `--speed-model`.
- `interfaces[]` entries have an optional `name`, `position_mm` (feature centre, build pose), `diameter_mm` or `size_mm`, and `clearance_mm`. They have no depth and no union id. Planning rule 4 gives every mating interface a `clearance_mm`.

A prototype on the repo's own functions cut a 22 mm bearing seat out of a 120 x 80 x 30 mm plate in three poses (flat, flipped, tilted by 90 and 30 degrees). Each gauge was one valid watertight solid with the exact radii 11.12 and 8.0, resting on Z = 0, at 5.3% of the part's volume. All cases together took 0.4 s.

## Goals / Non-Goals

**Goals:**
- One command from "this fit is risky" to a file that prints as it is.
- Gauge surfaces identical to the part's, in the same print direction.

**Non-Goals:**
- New plan fields. Everything needed is already in the plan, the gate report and `orientations.json`.
- Finding the smallest possible gauge.
- Running from the bundled project without the skill: `fit_gauge.py` is not added to `lib/`.

## Decisions

**1. Rotate first, then cut with a box aligned to the bed.** The order is: load with the accepted pose, rotate the solid and the interface position, intersect, move the result down to Z = 0. A box aligned to the build pose would leave slanted cut faces on any tilted part, so the gauge would stand on an edge. With this order the underside is a flat cut or the part's own underside.
- Pose lookup follows the delivered files exactly: the script is loaded with the entry stored under the part id (none for `copy_of` parts, as in `write_assembly.assemble`), and the solid is rotated by the entry stored under the union id (as in `deliverables._print_pose`).
- `intersect(..., clean=False)`: merging faces afterwards has broken solids with imported B-spline faces before, and a gauge gains nothing from it.

**2. A cube, not a fitted box.** The plan gives no depth, and `size_mm` does not say which axis is width. A cube with half edge `diameter / 2 + margin`, or half the diagonal of `size_mm` plus margin, contains the feature's outline in any pose. The part's own surfaces trim the rest away. A deep bore is shortened, which does not change its fit.
- Alternative: a thin slab like the 2.4 mm coupon in `bambu_p1s`. Rejected as the default: it loses seat shoulders and the depth that makes a tight fit tight.
- Alternative: add a depth field to the plan. Rejected: planner work for a small saving in plastic.

**3. More than one piece is an error, not a clean-up.** In the prototype, a slot between two walls was cut into two loose walls, and keeping only the larger one would have produced a gauge that tests nothing. A margin of 35 mm reached the floor and gave one piece. The command reports `gauge_disconnected` and names `--margin`; it does not grow the box by itself, because the right answer can also be that this fit has no small gauge.

**4. "Expensive" means at least 50 g solid weight, from the gate report.** The gate always computes it, so `suggest` only reads JSON and needs no CadQuery. 50 g is the limit `printcad` uses. It is a constant in the script, not a setting.
- The weight assumes 100% infill, so a sparse print weighs less. That errs towards offering, and an offer costs one line.
- Alternative: print time. More direct, but missing from most runs, and a lower bound when present.

**5. "Fit interface" means `clearance_mm` is declared.** The planner writes it for mating interfaces, so no list of types is needed. Zero counts, because `press_fit` is 0.0. `clearance_opening` is excluded: it is an opening for hands or cables. An interface without `clearance_mm` can still be cut on request.

**6. A command run in Phase 4, not a gate finding or a milestone.** The gate judges the part; a gauge offer is not a judgement, and its report should not change for it. The state machine lists steps that must happen, and this one is optional. By Phase 4 the orientation is accepted and the gate reports exist, and the user has not printed yet.
- `suggest` runs right after `build.py`. The offer goes next to "Output files" in the report, worded as "print this first".
- Agreeing, or asking later in the session, runs `cut`.

**7. The result is a post-delivery correction.** The existing flow already logs it, rebuilds, re-orients, re-gates and re-delivers. The phase doc adds only what is specific to gauges: which value to change (the constant in `parameters.py` when the plan value is an expression, else the plan's instance `params` and the interface's `clearance_mm`), and that clearance in this repo is per side, so a difference measured on a diameter counts half.

**8. The union must be named on multi-union parts.** Interfaces carry no union id, and the interface centre is usually in empty space, so guessing by position is unreliable. `suggest` lists the union ids for such a part so that the follow-up call can name one.

**9. Same conventions as `part_diff.py`.** One JSON object on stdout, prints of the part script redirected to stderr, errors as `{type, message, hint}`. It is a separate process, so a kernel crash cannot take anything else down.

## Risks / Trade-offs

- [The gauge's cut underside is a first layer; if the interface touches it, the first layer squish can make a bore tighter than in the part] -> The margin puts 5 mm below the feature's outline wherever the part has that much material. The offer tells the user to judge the fit from the top when the bore runs through to the bed.
- [A small gauge cools and warps less than a large part] -> The gauge tests clearance, not the whole print; the offer does not promise more than that.
- [An overhang in the gauge prints without the support the part would get] -> Same print direction, so the slicer sees the same overhang and the user applies the same support setting.
- [`position_mm` is wrong in the plan] -> A complete miss gives `gauge_empty`. For block-built features the gate's feature-presence check has already compared the position; for other types the user sees the gauge before printing.
- [The weight in a gate report predates an edit] -> It only decides whether to offer. `cut` itself refuses a stale orientation.
- [Threaded or very detailed interfaces make the boolean slow] -> The box limits the result, not the input; no timeout is added until a case shows up.

## Migration Plan

Additive. Existing projects get the two permission entries on their next `init_permissions.py` run; until then the command asks for permission once. Rollback: remove the script, the permission entries and the Phase 4 paragraph.
