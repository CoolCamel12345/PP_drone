# Concept B - mass, CG and inertia estimate (PRELIMINARY)

**Status:** PRELIMINARY ESTIMATE from concept geometry and placeholder hardware masses. Not validated, not weighed, not a released value.

Source script: `PDR/scripts/blender/pdr_cg_B.py` (rebuilds Concept B with `Mechanical/scripts/blender/concept_B.py`, read-only). Machine-readable results: `cg_inertia_concept_B.json`.

## Method
Printed parts: exact closed-mesh volume, centroid and second moment from the Blender concept mesh (signed tetrahedra), uniform effective density = 1.24 g/cm3 x effective-fill factor (assumption; slicer-based mass NOT available). Hardware: point masses at model positions with BOM.md placeholder masses; point masses carry no own inertia. Strap, standoffs, screws and wiring are lumped in a 15 g allowance at the plate mid-plane centre. Origin: x,y = frame centre; z = 4.0 mm in model coordinates (mid-plane between the two plates). X forward, Y left, Z up.

## Hardware placeholders (BOM.md snapshot)
| Item | Mass (g) | Position from origin x,y,z (mm) | Basis |
|---|---|---|---|
| motor_FL | 9.1 | [46.67, 46.67, 15.2] | motor body mid-height (9.2 mm above base); 9.1 g incl. leads per BOM.md |
| prop_FL | 1.18 | [46.67, 46.67, 27.15] | prop hub mid-height; 1.18 g per BOM.md |
| motor_FR | 9.1 | [46.67, -46.67, 15.2] | motor body mid-height (9.2 mm above base); 9.1 g incl. leads per BOM.md |
| prop_FR | 1.18 | [46.67, -46.67, 27.15] | prop hub mid-height; 1.18 g per BOM.md |
| motor_RR | 9.1 | [-46.67, -46.67, 15.2] | motor body mid-height (9.2 mm above base); 9.1 g incl. leads per BOM.md |
| prop_RR | 1.18 | [-46.67, -46.67, 27.15] | prop hub mid-height; 1.18 g per BOM.md |
| motor_RL | 9.1 | [-46.67, 46.67, 15.2] | motor body mid-height (9.2 mm above base); 9.1 g incl. leads per BOM.md |
| prop_RL | 1.18 | [-46.67, 46.67, 27.15] | prop hub mid-height; 1.18 g per BOM.md |
| FC_ESC_board | 5.6 | [0.0, 0.0, 10.2] | bbox centre of placeholder FC/ESC stack; 5.58 g (BETAFPV F4 AIO, BOM.md) - note placeholder model is a 2-board stack |
| battery | 62.0 | [-1.5, 0.0, -17.9] | bbox centre of placeholder 64x28x20 pack; 62 g (RDQ 3S 650 mAh, BOM.md) |
| wiring_fasteners_allowance | 15.0 | [0.0, 0.0, 0.0] | 15 g lumped allowance at plate mid-plane centre (assumption; spread over frame in reality) |

Hardware subtotal: **123.72 g**

## Printed parts (mesh volumes, 100% solid)
| Part | Volume (mm3) | Mass at 100% (g) | Centroid from origin (mm) |
|---|---|---|---|
| B_plate_bottom | 7322.9 | 9.08 | [0.0, 0.0, -4.5] |
| B_plate_top | 7979.6 | 9.89 | [-0.0, -0.0, 4.5] |
| B_arm_FL | 3421.5 | 4.24 | [30.876, 30.876, -0.0] |
| B_motor_cassette_FL | 877.7 | 1.09 | [47.027, 47.023, 4.5] |
| B_arm_FR | 3421.5 | 4.24 | [30.876, -30.876, -0.0] |
| B_motor_cassette_FR | 877.7 | 1.09 | [47.023, -47.027, 4.5] |
| B_arm_RR | 3421.5 | 4.24 | [-30.876, -30.876, -0.0] |
| B_motor_cassette_RR | 877.7 | 1.09 | [-47.027, -47.023, 4.5] |
| B_arm_RL | 3421.5 | 4.24 | [-30.876, 30.876, -0.0] |
| B_motor_cassette_RL | 877.7 | 1.09 | [-47.023, 47.027, 4.5] |
| B_service_hatch | 6303.3 | 7.82 | [0.0, -0.0, 14.344] |
| B_battery_tray | 11408.5 | 14.15 | [5.048, 0.001, -21.602] |
| B_skid_L | 2230.6 | 2.77 | [-0.0, 30.0, -38.0] |
| B_skid_strut_LF | 1479.5 | 1.83 | [28.0, 26.0, -21.5] |
| B_skid_strut_LA | 1479.5 | 1.83 | [-28.0, 26.0, -21.5] |
| B_skid_R | 2230.6 | 2.77 | [-0.0, -30.0, -38.0] |
| B_skid_strut_RF | 1479.5 | 1.83 | [28.0, -26.0, -21.5] |
| B_skid_strut_RA | 1479.5 | 1.83 | [-28.0, -26.0, -21.5] |

Total printed volume: **60590.6 mm3**

## Results by infill assumption (assumption labels, not slicer output)
| Scenario | Effective fill | Printed mass (g) | Total mass (g) | CG x,y,z from origin (mm) | CG below rotor plane (mm) | Ixx / Iyy / Izz (g mm2) | Ixx / Iyy / Izz (kg m2) |
|---|---|---|---|---|---|---|---|
| solid_100pct_upper_bound | 1.0 | 75.13 | 198.85 | [-0.109, 0.0, -4.574] | 31.72 | 185233 / 194053 / 279354 | 1.85e-04 / 1.94e-04 / 2.79e-04 |
| effective_40pct | 0.4 | 30.05 | 153.77 | [-0.419, 0.0, -3.814] | 30.96 | 146660 / 150245 / 219275 | 1.47e-04 / 1.50e-04 / 2.19e-04 |
| effective_25pct | 0.25 | 18.78 | 142.5 | [-0.527, 0.0, -3.549] | 30.7 | 136978 / 139248 / 204249 | 1.37e-04 / 1.39e-04 / 2.04e-04 |

Products of inertia (g mm2) are in the JSON file; they are small for a nearly symmetric layout but not zero.

## Caveats
- Prop-plane reference z = prop hub centre (model z 31.15 mm) minus origin; positive value = CG below the rotor plane.
- Skid tubes are assumed PLA of the model volume (material TBD); strap treated as hardware in the allowance.
- No printed-part wall/infill model, no wire routing, no solder/adhesive, no motor internals, no battery lead mass beyond 62 g pack figure.
- Intended for first-order architecture/controls placeholders only; replace with weighed components and measured CG before any inertial parameters are used in simulation.
- The 100% solid case is a geometric upper bound only; effective 40% and 25% are labelled assumptions with no supporting slicer run.
- Origin z is the plate mid-plane (model z = 4.0 mm). Add 4.0 mm to the reported z to recover model coordinates.
