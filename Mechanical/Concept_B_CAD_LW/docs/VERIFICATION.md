# Verification record

Produced by `scripts/verify_all.py` in a fresh `freecadcmd` process after saving (`docs/verification.json`). This verifies file integrity and consistency of the model; it does not verify the design.

- Assembly reopened: 220 links (118 assembled + 118 exploded), unresolved 0, links pointing outside the tree 0, joints 109, invalid objects 0.
- Explode toggle: bounding diagonal 249.62 mm at factor 0 vs 423.84 mm at factor 1 (toggles = True).
- Hide/show: {'object': 'BottomPlate', 'hidden_ok': True, 'shown_ok': True}.
- Whole-assembly STEP: 110 solids, valid = True.

| Part | Solids | Valid | STEP vol err % | STL watertight | STL vol err % |
|---|---|---|---|---|---|
| CB01_BottomPlate | 1 | True | 0.0 | True | 0.014 |
| CB02_TopPlate | 1 | True | 0.0 | True | 0.009 |
| CB03_Hatch | 1 | True | 0.0 | True | 0.002 |
| CB04_Arm | 1 | True | 0.0 | True | 0.008 |
| CB05_MotorCassette | 1 | True | 0.0 | True | 0.029 |
| CB06_ArmClampPlate | 1 | True | 0.0 | True | 0.034 |
| CB07_LandingStrut | 1 | True | 0.0 | True | 0.002 |
| CB09_BatteryTray | 1 | True | 0.0 | True | 0.056 |
| HW_M2_Nut | 1 | True | 0.0 | True | 0.049 |
| HW_M2x6 | 1 | True | 0.0 | True | 0.166 |
| HW_M2x7 | 1 | True | 0.0 | True | 0.166 |
| HW_M3_Nut | 1 | True | 0.0 | True | 0.062 |
| HW_M3x10 | 1 | True | 0.0 | True | 0.166 |
| HW_M3x14 | 1 | True | 0.0 | True | 0.166 |
| HW_M3x20 | 1 | True | 0.0 | True | 0.166 |
| HW_M3x6 | 1 | True | 0.0 | True | 0.165 |
| HW_M3x8 | 1 | True | 0.0 | True | 0.165 |
| PH01_Motor_XING2_1404 | 1 | True | 0.0 | True | 0.165 |
| PH02_Prop_Hurricane3016 | 1 | True | 0.0 | True | 0.058 |
| PH03_Battery_3S650 | 1 | True | 0.0 | True | 0.0 |
| PH04_AIO_FC_26x26 | 1 | True | 0.0 | True | 0.001 |
| PH05_XT30_Lead | 1 | True | 0.0 | True | 0.024 |
| PH06_Capacitor | 1 | True | 0.0 | True | 0.166 |
| PH07_Strap | 1 | True | 0.0 | True | 0.0 |

Sketch constraint status is recorded per part in `docs/build_logs/*.json` (all sketches fully constrained, solver 0).

## Parametric-change test (on a scratch copy of the whole tree, `CB_ROOT` set)

Changed `motor_xy` from 46.7 to 50.7 mm in the copy's `scripts/cb_params.py`, then ran build_parts, rebuild_assembly, inspect_assembly and verify_all with `CB_ROOT` at the copy. Result: arm radial extent grew by 4 x sqrt(2) = 5.66 mm (arm bounding-box x end 85.044 to 90.701 mm), envelope grew to +/-88.95 mm, motor alignment offsets stayed 0, interference pairs stayed 0, every link resolved inside the copy (none to the original), and exploded toggle still worked.
What propagates: everything driven from `cb_params.py` on a rebuild. What does not: editing only the assembly file's Params moves joint frames but not part geometry; editing a part file's Params changes that part only, and the assembly must be re-solved. A change that is not applied in all three places leaves the model inconsistent. Not tested: GUI editing, an assembly-file-only edit.

Not verified: opening in the FreeCAD GUI (only headless), STEP import into other CAD packages, STL slicing, real print tolerances.
