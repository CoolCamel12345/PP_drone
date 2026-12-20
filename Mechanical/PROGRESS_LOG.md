# Mechanical Sprint Progress Log (2026-12-20)

## Work completed
- Shared spec written (`design_notes/CONCEPT_SPEC.md`) from BOM/project hardware placeholders; four concept architectures defined.
- Blender (me): procedural library + four concept builders; each concept has separate components (printed parts, hardware placeholders, fasteners, markings), exploded collection, studio, 5 cameras. 20 renders at 1920x1080 (Cycles, Metal GPU), contact sheets, overview.
- FreeCAD (subagent `freecad-cad-engineer`, launched and completed): four master documents with a Params spreadsheet, fully constrained sketches bound to Params, PartDesign bodies, App::Link assemblies with prop-disc envelopes and PLACEHOLDER bodies, STEP + STL, validation JSON.
- Verification I ran independently: FreeCAD files re-opened in a fresh process (no recompute errors, all bodies valid, 0 unsolved sketches, 315-424 expression bindings per file); Blender printed meshes re-opened and checked watertight, with STL round-trip volume match (A 8, B 18, C 12, D 18 printed parts, all pass); clearance checks (prop gap >= 8 mm, printed structure vs blade plane >= 3 mm) pass for all four.

## Design decisions
- Concept B recommended for further development (proposed DD-015, needs lead approval); rationale in `comparison/ENGINEERING_COMPARISON.md`.
- C uses a stretched-X (motors +/-58, +/-43 mm) so a 28 mm-wide battery fits the prop-free central corridor; raised from 54 mm after the clearance check showed 0.75 mm margin.
- D prop-guard hoops sit above/around the blade plane on spokes below the blades, so propellers stay open and unobstructed.

## Assumptions (all labelled in files)
Prop Ø76.5, motor Ø19.9 x 18.4 with 9x9 M2 pattern, FC 26x26 pattern with placeholder 32x32x8 stack, battery 64x28x20 (+clearance), PLA 1.24 g/cm3. Prop blade plane 17.5 mm above motor base (hub/retention unverified). Mass figures are 100%-infill geometric upper bounds, printed parts only.

## Problems encountered
- Blender exact-boolean failures (empty meshes / a hard crash) from overlapping joined cutters and ~30 sequential cuts: fixed by joining only non-overlapping cutters.
- Initial lighting 170x too dark (Cycles treats 1 BU as 1 m); recalibrated. Hero camera framing and detail cameras re-done.
- Real defects found by checks, then fixed: C battery cradle only 0.75 mm from the prop tip circle (stance widened); B hatch cavity touched its chamfered wall (zero wall) and arm-clamp screw heads overlapped the hatch footprint (clamp positions moved, boss added).
- FreeCAD: deprecated Support/Midplane API names; self-intersecting skid polygon in C caught by manifold check.

## Remaining work
- Reconcile Blender and FreeCAD geometry into one master (FreeCAD recommended); the listed deviations (comparison section 4) are real differences.
- Replace placeholders with measured motor, prop, FC and battery dimensions; verify prop retention, motor can/clamp fit, FC outline.
- B: confirm 3.75 mm hatch-to-prop plan clearance (FreeCAD), clamp-post creep, CG and landing stability. D: redesign guard supports (FreeCAD guard posts are weak) and evaluate guard drag. C: stiffness of the 4 mm plate and cantilevered cradle.
- Add fillets, fastener details, tolerances, print orientation; slice for real mass; structural analysis before any claim of strength.
- Fixed test-print of one arm joint before committing to B.
