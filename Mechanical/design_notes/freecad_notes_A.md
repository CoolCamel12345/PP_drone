# FreeCAD notes - Concept A (Compact Tactical)

PRELIMINARY concept geometry. Not released, not tolerance-checked, no structural analysis, not flight-approved. Hardware dimensions are candidates/placeholders from BOM.md.

- Native file: `Mechanical/freecad/concept_A_compact_tactical/PPDrone_Concept_A_Master.FCStd` (spreadsheet `Params`, one PartDesign Body per component, `Assembly` App::Part of App::Link instances).
- Build script: `Mechanical/scripts/freecad/build_concept_A.py` (shared: `ppd_helpers.py`, `ppd_common.py`); validate with `validate.sh A`; export check `verify_exports.py`.
- STEP: `Mechanical/step/PPDrone_Concept_A_Master.step`; STL (per unique part, local frame): `Mechanical/stl/concept_A/<part>.stl` (files prefixed `A_` in that folder belong to the Blender model).
- Validation: `Mechanical/freecad/concept_A_compact_tactical/validation_A.json/.txt`.
- Parameters: all in `Params` (unit column, status/comment column; hardware-dependent items flagged PLACEHOLDER/CANDIDATE/ASSUMPTION/DEVIATION). Sketch dimensional constraints and Pad/Pocket lengths are bound to Params by expression; placements of assembly links bind to Params for x/y/z (arm rotation angles are numeric).
- Mass: geometric upper bound (PLA 1.24 g/cm3, 100% infill), printed parts only, excluding hardware/fasteners. It is not slicer output.
- Known limits common to all concepts: motor retention, prop nut stack-up, FC outline/stack height, battery pack size, wiring paths, bolt lengths and heat-set inserts are unverified; fillets are limited; no draft/tolerance compensation; screw heads/nuts not modelled.

## Concept A specifics
- Parts: ShellLower (integral four swept arms, motor seats, four feet, bosses, FC posts, drawer opening), ShellUpper (cover with vents, chamfer), BatteryDrawer (cap + U tray). Simpler parametric model (no separate arm bodies, by design: integral arms).
- Deviations from CONCEPT_SPEC: body 104 x 48 (spec 86 x 46) because a 64 mm battery and a 32 mm FC stack must sit in line inside one shell; arm root at 27 mm. Body height 30 as spec.
- Prop plane at z=35.9, upper shell top z=30 (5.9 mm clear). Min prop-prop gap 14.0 mm.
- Known issues: drawer tray end touches FC placeholder (16 mm3, 1 mm overlap in x) and 4 mm3 skin overlap at the opening; FC placeholder corners are square while the nose narrows (checked only to ~0.4 mm); no battery retention latch; feet are plain cylinders; thin 1.3 mm walls near boss holes.
