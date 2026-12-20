# FreeCAD notes - Concept B (Modular Industrial)

PRELIMINARY concept geometry. Not released, not tolerance-checked, no structural analysis, not flight-approved. Hardware dimensions are candidates/placeholders from BOM.md.

- Native file: `Mechanical/freecad/concept_B_modular_industrial/PPDrone_Concept_B_Master.FCStd` (spreadsheet `Params`, one PartDesign Body per component, `Assembly` App::Part of App::Link instances).
- Build script: `Mechanical/scripts/freecad/build_concept_B.py` (shared: `ppd_helpers.py`, `ppd_common.py`); validate with `validate.sh B`; export check `verify_exports.py`.
- STEP: `Mechanical/step/PPDrone_Concept_B_Master.step`; STL (per unique part, local frame): `Mechanical/stl/concept_B/<part>.stl` (files prefixed `B_` in that folder belong to the Blender model).
- Validation: `Mechanical/freecad/concept_B_modular_industrial/validation_B.json/.txt`.
- Parameters: all in `Params` (unit column, status/comment column; hardware-dependent items flagged PLACEHOLDER/CANDIDATE/ASSUMPTION/DEVIATION). Sketch dimensional constraints and Pad/Pocket lengths are bound to Params by expression; placements of assembly links bind to Params for x/y/z (arm rotation angles are numeric).
- Mass: geometric upper bound (PLA 1.24 g/cm3, 100% infill), printed parts only, excluding hardware/fasteners. It is not slicer output.
- Known limits common to all concepts: motor retention, prop nut stack-up, FC outline/stack height, battery pack size, wiring paths, bolt lengths and heat-set inserts are unverified; fillets are limited; no draft/tolerance compensation; screw heads/nuts not modelled.

## Concept B specifics
- Parts: BottomPlate (cradle rails, strap slots, bolt holes), TopPlate (FC posts), Hatch (vented, 2 ear lugs), Arm x4 (replaceable; integral 21 mm clamp posts double as plate standoffs, 2 x M3 per arm), MotorCassette x4 (M2 9x9 pattern, M3 to arm), Skid x2 (bolt-on). Arm local origin = clamp centre; cassette origin = motor axis.
- Layout decision: battery sits between the plates (slides in through open ends), FC stack above the top plate under the hatch; arms lie on the bottom plate, so the prop plane (z=20.4) sits above all structure.
- Deviations: plate 64 x 64 (spec 64 x 46) so arm clamp posts clear the battery bay; plate spacing = battery_H+1 = 21 (spec 20); total envelope taller than spec 28 mm because of the hatch.
- Hatch-to-prop clearance only 3.75 mm in plan (hatch octagon corner); hatch/FC placeholder overlap 1.1 mm3 (FC corners). Arm clamp relies on plate compression of printed posts (creep unverified).
