# Concept B: Blender model vs FreeCAD master

Dated 2026-12-20. Concept geometry only: no tolerances, no structural or aerodynamic analysis, hardware dimensions are PLACEHOLDER / CANDIDATE (see `BOM.md`). Figure: `PDR/figures/diagrams/13_layout_comparison.png`.

## Status of the choice

Which model is the source of truth is a **design decision** (risk **R-14** in the PDR risk register: "CAD inconsistency: Blender and FreeCAD layouts differ"). It has not been approved by the project lead.
**Recommended (proposed): the FreeCAD master**, because it is parametric (named `Params` sheet with status flags), carries real hole and pocket features, passes the geometric checks in `Mechanical/freecad/concept_B_modular_industrial/validation_B.txt` (geometry only, not fit or flight), and the drawings in this PDR (`PP_Drone_B_Part_Drawings.pdf`) were produced from it. `Mechanical/comparison/ENGINEERING_COMPARISON.md` section 4 already recommends the same. The Blender model would then be re-derived from the FreeCAD STEP export.

Consequence for the deck: the renders in `PDR/renders/B/`, the CG / inertia estimate (`PDR/supporting/calculations/cg_inertia_concept_B.*`) and the Blender-based dimension sheets describe the **Blender layout**, not the master. Do not mix their numbers with the drawings.

## Differences that can be substantiated

Sources: Blender STL bounding boxes (`Mechanical/stl/concept_B/B_*.stl`, measured here), `Mechanical/comparison/metrics_concept_B.json`, `PDR/renders/B/dim_meta.json`, `ENGINEERING_COMPARISON.md`; FreeCAD `freecad_B_dump.json` (Params, sketches, links) and `validation_B.txt`.

| # | Attribute | Blender Concept B | FreeCAD master | Evidence |
|---|---|---|---|---|
| 1 | Printed solids | 18 (2 plates, 4 arms, 4 cassettes, hatch, tray, 2 skid rails, 4 skid struts) | 13 instances of 6 unique bodies (BottomPlate, TopPlate, Hatch, Arm x4, MotorCassette x4, Skid x2) | metrics (18 printed); dump links |
| 2 | Plate size | 68 x 48 x 3 mm each (STL bbox x +/-34, y +/-24) | 64 x 64 x 3 mm (`plate_L`, `plate_W`, `plate_t`), 3 mm corner chamfer; `plate_W` is flagged DEVIATION from the 46 mm spec so the clamp posts clear the battery bay | STL bbox; Params |
| 3 | Plate features | plain plates (standoff and screw holes not dimensioned here) | bottom plate +4 mm battery rails (total height 7 mm); top plate +3 mm FC posts (total 6 mm); both plates have 2 strap slots 3 x 16 mm | dump bodies and sketches |
| 4 | Plate spacing | 6 mm gap between plates (bottom z -2 to 1, top z 7 to 10) holds the 6 mm arms | 21 mm bay between plates (`bay_gap` = `battery_H` + 1 mm, ASSUMPTION), holds the battery | dim_meta; Params |
| 5 | Arm mounting | 6 mm arm clamped between the plates, 6 separate standoffs (hardware), 2 clamp screws per arm | arm lies on the bottom plate, 2 integral clamp posts 7 mm dia x 21 mm high, 2 through bolts per arm, no standoffs | metrics (6 standoffs); Arm sketches |
| 6 | Arm part | volume 3421.5 mm$^3$ (4.24 g bound) | volume 4059.7 mm$^3$ (5.03 g bound), length from clamp origin 46.04 mm, 12 x 6 mm section plus posts | metrics; dump |
| 7 | Cassette part | volume 877.7 mm$^3$ (1.09 g) | volume 1214.7 mm$^3$ (1.51 g), 26 x 16 x 5 mm with boss and 9 x 9 mm M2 pattern | metrics; dump |
| 8 | Battery location | underslung strapped tray below the bottom plate: 72 x 35 x 24 mm, z -26 to -2, volume 11408 mm$^3$ | between the plates on two 56 x 2 x 4 mm rails (clear gap 30 mm for a 28 mm pack); no tray, no strap | tray STL; dump |
| 9 | FC cover (hatch) | 38 x 38 x 12.5 mm (z 10 to 22.5), 4 corner screws at (+/-15.5, +/-15.5) | octagonal 36 x 36 body with two lugs, 36 x 58 x 12.6 mm overall, 2 lug bolts at (0, +/-24) | hatch STL; metrics fastener names; dump |
| 10 | Skids | 2 rails 80 x 6 x 6 mm plus 4 struts (8 x 13.8 x 31 mm each, leaning bars), 4 strut screws | 2 bolt-on skids 96 x 8 x 22 mm with two integral uprights each (x = +/-14), 2 bolts each, no struts | STL bboxes; dump |
| 11 | Modelled fasteners | 24 screws (8 clamp, 8 cassette, 4 hatch, 4 strut) | none modelled; clearance holes only (22 at 3.4 mm, 20 at 2.2 mm) | metrics; part_family_table |
| 12 | Printed mass bound (100 % infill) | 75.1 g | 77.2 g | metrics; validation_B |
| 13 | Envelope | 170 x 170 x 70.9 mm swept-disc value (`dim_meta`: 2 x (motor offset + tip radius), blade-pose independent); the mesh span recorded in `metrics_concept_B.json` and `ENGINEERING_COMPARISON.md` is 152.9 x 162.1 x 70.9 mm (the two Blender-side numbers are not reconciled here) | 169.9 x 169.9 x 61.6 mm; the top is the hatch (z = 26.1), props at z 20.4 to 21.4 | dim_meta; validation_B |
| 14 | Prop model | placeholder blade mesh, swept diameter 76.66 mm | flat disc 76.5 mm dia x 1 mm (`prop_d`, `prop_t`) | dim_meta; Params |
| 15 | Prop gap | 16.84 mm | 16.9 mm (about the same) | metrics; validation_B |
| 16 | Structure to prop clearance | 17.5 mm printed structure to blade plane (vertical) | 3.75 mm plan-view clearance, hatch chamfer face to prop disc (reproduced: the distance from the prop centre $(46.7, 46.7)$ to the hatch chamfer face $x + y = 34$ is $d = \lvert 46.7 + 46.7 - 34 \rvert / \sqrt{2} = 42.0\ \mathrm{mm}$, and $42.0 - 38.25 = 3.75\ \mathrm{mm}$) | metrics; validation_B |
| 17 | Part commonality | arms and cassettes congruent by 90 degree rotations (vertex sets match, measured), skid L/R congruent by 180 degree rotation, 4 struts congruent: about 8 unique designs in 18 solids | one body each for Arm, MotorCassette, Skid (placed by App::Link rotation or translation only): 6 unique in 13 instances | STL comparison; dump links |

Items 15 and 17 are the same in substance. Item 16 compares two different metrics (vertical, structure to blade plane, versus plan view, hatch to prop disc) and must not be read as an improvement or a regression. Item 13 should quote the swept-disc value only with that label.

## Same in both models

Motor positions (+/-46.67 mm Blender, +/-46.7 mm FreeCAD, 132 mm diagonal), 4-arm X layout, PLA assumed, FC stack on the top plate under a service hatch, bolt-on skids, arms and cassettes as replaceable modules.

## What this document does not establish

No STEP-level or mesh-level overlay of the two models was made; "congruent" means identical rounded vertex sets under the stated rotation. No claim is made that either model fits real hardware. The 3.75 mm FreeCAD plan clearance passes the 3 mm project check by only 0.75 mm and depends on the placeholder prop diameter (76.5 mm, CANDIDATE).
