# FreeCAD notes - Concept C (Aerospace Minimalist)

PRELIMINARY concept geometry. Not released, not tolerance-checked, no structural analysis, not flight-approved. Hardware dimensions are candidates/placeholders from BOM.md.

- Native file: `Mechanical/freecad/concept_C_aerospace_minimalist/PPDrone_Concept_C_Master.FCStd` (spreadsheet `Params`, one PartDesign Body per component, `Assembly` App::Part of App::Link instances).
- Build script: `Mechanical/scripts/freecad/build_concept_C.py` (shared: `ppd_helpers.py`, `ppd_common.py`); validate with `validate.sh C`; export check `verify_exports.py`.
- STEP: `Mechanical/step/PPDrone_Concept_C_Master.step`; STL (per unique part, local frame): `Mechanical/stl/concept_C/<part>.stl` (files prefixed `C_` in that folder belong to the Blender model).
- Validation: `Mechanical/freecad/concept_C_aerospace_minimalist/validation_C.json/.txt`.
- Parameters: all in `Params` (unit column, status/comment column; hardware-dependent items flagged PLACEHOLDER/CANDIDATE/ASSUMPTION/DEVIATION). Sketch dimensional constraints and Pad/Pocket lengths are bound to Params by expression; placements of assembly links bind to Params for x/y/z (arm rotation angles are numeric).
- Mass: geometric upper bound (PLA 1.24 g/cm3, 100% infill), printed parts only, excluding hardware/fasteners. It is not slicer output.
- Known limits common to all concepts: motor retention, prop nut stack-up, FC outline/stack height, battery pack size, wiring paths, bolt lengths and heat-set inserts are unverified; fillets are limited; no draft/tolerance compensation; screw heads/nuts not modelled.

## Concept C specifics
- Parts: SpinePlate (lightening windows, FC posts), BladeArm x4 (tapered 9 -> 6 mm, 5 mm thick, fuller groove, integral motor seat), Canopy (vented, 2 bosses), BatteryRailClip (T-slot underslung rail, floor windows), SkidLoop x2 (bolt to rail-clip walls).
- Arms are swept (about 73 deg from the x axis) and lap under the spine plate; root positions (+-41, +-10). Stretched-X motors at (+-52, +-43). Arm direction angles are numeric in the assembly (atan2); everything else is expression-bound.
- Deviations: spine plate 98 x 40 at the widest (spec 30) because rail-clip bolts need material; battery clearance 1.5 mm per side (spec 3 mm); arm root width 9 mm (spec 10) for FL/FR clearance.
- Min prop-prop gap 9.5 mm (adjacent motors 86 mm apart across Y). Skid loop bolts into 2.4 mm cradle walls: needs heat-set/nut design. Rail-clip lip bolt edge distance about 2 mm.
