# FreeCAD notes - Concept D (Protective / Robust)

PRELIMINARY concept geometry. Not released, not tolerance-checked, no structural analysis, not flight-approved. Hardware dimensions are candidates/placeholders from BOM.md.

- Native file: `Mechanical/freecad/concept_D_protective_robust/PPDrone_Concept_D_Master.FCStd` (spreadsheet `Params`, one PartDesign Body per component, `Assembly` App::Part of App::Link instances).
- Build script: `Mechanical/scripts/freecad/build_concept_D.py` (shared: `ppd_helpers.py`, `ppd_common.py`); validate with `validate.sh D`; export check `verify_exports.py`.
- STEP: `Mechanical/step/PPDrone_Concept_D_Master.step`; STL (per unique part, local frame): `Mechanical/stl/concept_D/<part>.stl` (files prefixed `D_` in that folder belong to the Blender model).
- Validation: `Mechanical/freecad/concept_D_protective_robust/validation_D.json/.txt`.
- Parameters: all in `Params` (unit column, status/comment column; hardware-dependent items flagged PLACEHOLDER/CANDIDATE/ASSUMPTION/DEVIATION). Sketch dimensional constraints and Pad/Pocket lengths are bound to Params by expression; placements of assembly links bind to Params for x/y/z (arm rotation angles are numeric).
- Mass: geometric upper bound (PLA 1.24 g/cm3, 100% infill), printed parts only, excluding hardware/fasteners. It is not slicer output.
- Known limits common to all concepts: motor retention, prop nut stack-up, FC outline/stack height, battery pack size, wiring paths, bolt lengths and heat-set inserts are unverified; fillets are limited; no draft/tolerance compensation; screw heads/nuts not modelled.

## Concept D specifics
- Parts: ArmourTub (integral arm ears, FC posts, cradle/lid bosses), ArmourLid (vented, chamfered), RollBar, DeepArm x4 (14 x 8, twin gusset fins, motor seat), PropGuard x4 (ring ID 83.5 / OD 91.5, 12 tall, two 3 mm posts bolting to the lid top), TallLeg x4 (46 mm, bolt through arm and ear), CrossBrace x2, BatteryCradle (belly T-slot). Simpler parametric model.
- Deviations: guard ID 83.5 (spec 82) to keep >= 3 mm radial clearance to the 76.5 mm prop (3.5 mm achieved; spec value gives 2.75 mm). Prop plane z=49.9 so guard ring clears the lid top (z=40).
- Known issues: guard rings are supported only by two short posts on the lid (structurally weak, needs redesign, e.g. struts to arms); legs and cross-braces overlap 311 mm3 each (intended bonded joints, not a clean assembly interface); cross-brace x position (53 mm) is hand-derived from leg geometry; arm stubs are short (35 mm) because tub nearly reaches the motors; upper-bound printed mass 241 g at 100% infill is far above the others and the real figure is not estimated here.
