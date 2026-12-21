# Concept B part family and modularity (FreeCAD master)

Generated 2026-12-20 by `PDR/scripts/drawings/make_part_family.py` from `freecad_B_dump.json` and the drawing manifest. Concept geometry, not released, no tolerances. Masses are 100 % infill upper bounds, $m \le \rho V$ with $\rho = 1.24\ \mathrm{g/cm^3}$ (PLA, assumed) and $V$ the BRep volume, not slicer output. Print orientations are PROPOSED only and have not been checked in a slicer.

## Part commonality

- Unique printed parts in the FreeCAD master: **6**; printed instances: **13** (commonality 2.17 instances per unique part).
- 10 of the 13 instances come from 3 repeated designs (Arm x4, MotorCassette x4, Skid x2); BottomPlate, TopPlate and Hatch are single.
- Printed mass upper bound, all instances: 77.22 g (agrees with the 77.2 g in `validation_B.txt`).
- The Blender concept model has 18 printed solids; the FreeCAD master has 13 printed instances (see `blender_vs_freecad_B.md`).

## Fastener counts derived from model hole features

| Interface | Holes in model | Per | Note |
|---|---|---|---|
| Arm clamp bolts (through top plate, post, arm, bottom plate) | 2 | arm | 3.4 mm clearance holes (M3 assumed) |
| Cassette to arm | 2 | cassette | 3.4 mm, 19 mm pitch |
| Motor to cassette | 4 | motor | 2.2 mm (M2 assumed), 9 x 9 mm PLACEHOLDER pattern |
| Skid to bottom plate | 2 | skid | 3.4 mm |
| Hatch to top plate | 2 | hatch | 3.4 mm lugs |
| FC stack to top plate | 4 | stack | 2.2 mm, 26 x 26 mm PLACEHOLDER pattern |

**Replacement effort (number of fasteners to undo, from the table above):**

- Replace one **arm module** (arm + cassette + motor kept together): **2** clamp bolts.
- Replace only the **printed arm** (keep cassette and motor): **4** (2 clamp + 2 cassette bolts).
- Replace only the **cassette** (move the motor to the new one): **6** (2 cassette bolts + 4 motor screws).
- Replace one **skid**: **2** bolts. Replace the **hatch**: **2** bolts.

Total clearance-hole fastener sites in the master: 22 at 3.4 mm and 20 at 2.2 mm. These are hole counts, not a bill of fasteners: thread type, nuts or heat-set inserts, head type and lengths are not specified in the model. Excludes motor-lead disconnection.

Observation (assumption-based, verify with real hardware): the cassette bolt line sits 9.5 mm either side of the motor axis, inside the CANDIDATE motor body radius of 9.95 mm, so one end of each cassette bolt lies under the motor; access order (motor off first, or bolts from below) should be confirmed. Likewise the four 2.2 mm M2 holes on the 9 x 9 mm pattern reach radius 7.46 mm, beyond the 7 mm radius of the seat boss, so the boss edge is notched (visible in the drawing and in the STL).

## Part table

| ID | Part | Qty | Bounding box X x Y x Z (mm) | Mass bound each / total (g) | Interchangeable between positions | Handed | Mates with |
|---|---|---|---|---|---|---|---|
| B-01 | BottomPlate | 1 | 64 x 64 x 7 | 15.52 / 15.52 | no | n/a (single) | Arm x4 (posts/clamp bolts), TopPlate (via arm posts, 21 mm bay), Skid x2, battery (placeholder, between plates) |
| B-02 | TopPlate | 1 | 64 x 64 x 6 | 14.65 / 14.65 | no | n/a (single) | Arm x4 (clamp bolts), Hatch, FC stack (placeholder), BottomPlate (via arm posts) |
| B-03 | Hatch | 1 | 36 x 58 x 12.6 | 6.0 / 6.0 | no | n/a (single) | TopPlate (2 lug bolts), over FC stack (placeholder) |
| B-04 | Arm | 4 | 53.54 x 12 x 21 | 5.03 / 20.14 | yes | not handed; one part for all four positions | BottomPlate + TopPlate (clamp bolts), MotorCassette (2 bolts) |
| B-05 | MotorCassette | 4 | 26 x 16 x 5 | 1.51 / 6.03 | yes | not handed; one part for all four positions | Arm (2 bolts), motor (4 x M2, placeholder) |
| B-06 | Skid | 2 | 96 x 8 x 22 | 7.44 / 14.88 | yes | not handed; left and right skid are the same part | BottomPlate (2 bolts each) |
| B-07 | BatteryTray | 1 | 72 x 35 x 24 | 14.15 / 14.15 | n/a (single) | n/a | Blender concept only (not in FreeCAD master) |
| B-08 | SkidStrut | 4 | 8 x 13.8 x 31 | 1.83 / 7.34 | yes (4 struts congruent under rotation about Z: see drawing_verification.md) | not handed (RF/RA = LF rotated 180 deg about Z) | Blender concept only (not in FreeCAD master) |

B-07 and B-08 exist only in the Blender concept mesh (lower confidence, not in the master CAD).

## Interfaces, interchangeability evidence and proposed print orientation

### B-01 BottomPlate (qty 1)

- Interfaces: 8 x clearance holes (3.4 mm, M3 assumed) arm clamp, 4 pairs at 8 mm pitch, radius 30 / 38 mm on the 45 degree diagonals; 4 x clearance holes (3.4 mm) skid bolts at (+/-14, +/-27) mm; 2 x strap slots 3 x 16 mm at x = +/-22 mm; 2 x battery cradle rails 56 x 2 x 4 mm high at y = +/-16 mm
- Interchangeable between positions: **no**. Evidence: unique part (qty 1); asymmetric (rails and slots along X, skid holes at y = +/-27)
- Handed / mirrored: n/a (single)
- Print orientation (PROPOSED, not slicer-checked): Flat, underside on bed, rails up (as modelled, Z up). No overhangs in the model; support need not evaluated.

### B-02 TopPlate (qty 1)

- Interfaces: 8 x clearance holes (3.4 mm) arm clamp (same pattern as bottom plate); 2 x clearance holes (3.4 mm) hatch lugs at (0, +/-24) mm; 4 x FC posts 5 mm dia x 3 mm high with 2.2 mm holes on 26 x 26 mm (PLACEHOLDER pattern); 2 x strap slots 3 x 16 mm at x = +/-22 mm
- Interchangeable between positions: **no**. Evidence: unique part (qty 1); FC post and hatch-lug pattern fix its orientation
- Handed / mirrored: n/a (single)
- Print orientation (PROPOSED, not slicer-checked): Flat, underside on bed, FC posts up (as modelled, Z up).

### B-03 Hatch (qty 1)

- Interfaces: 2 x lug holes 3.4 mm at (0, +/-24) mm to top plate; cavity 32.8 x 32.8 x 11 mm (FC stack, PLACEHOLDER 8 mm stack height); 3 x roof vent slots 2.4 x 16 mm
- Interchangeable between positions: **no**. Evidence: unique part (qty 1); lug holes (0, +/-24) are symmetric in Y, but the part is not mirrored or duplicated
- Handed / mirrored: n/a (single)
- Print orientation (PROPOSED, not slicer-checked): Inverted: roof (vented face) on bed, open cavity and lugs facing up. Avoids bridging the 32.8 mm cavity roof.

### B-04 Arm (qty 4)

- Interfaces: 2 x clamp posts 7 mm dia x 21 mm high at 8 mm pitch, each with a 3.4 mm through hole (to both plates); 2 x 3.4 mm cassette bolt holes at 19 mm pitch (motor axis 32.04 mm from origin); 1 x lightening slot 4 x 7.54 mm
- Interchangeable between positions: **yes**. Evidence: 4 App::Link placements of ONE body 'Arm': pure Z rotations (yaw [-135.0, -45.0, 45.0, 135.0] deg, pitch/roll 0) about a common radius 34.0 mm; no mirror transform. Arm is symmetric about its own X axis (sketch check: True), so no left/right hand.
- Handed / mirrored: not handed; one part for all four positions
- Print orientation (PROPOSED, not slicer-checked): Flat, plate underside on bed, 21 mm posts vertical (as modelled, Z up). The posts then stand across the layer lines; strength in this orientation is NOT assessed.

### B-05 MotorCassette (qty 4)

- Interfaces: 2 x 3.4 mm holes at 19 mm pitch to arm; 4 x 2.2 mm holes (M2 assumed) on 9 x 9 mm square to motor (PLACEHOLDER pattern); 7 mm bore (PLACEHOLDER) and 14 mm x 2 mm seat boss
- Interchangeable between positions: **yes**. Evidence: 4 App::Link placements of ONE body 'Cassette': pure Z rotations (yaw [-135.0, -45.0, 45.0, 135.0] deg). Symmetric about X and Y (sketch check: True). Note: CW/CCW prop rotation is a motor/prop matter, not a printed-part difference.
- Handed / mirrored: not handed; one part for all four positions
- Print orientation (PROPOSED, not slicer-checked): Flat, base on bed, boss up (as modelled, Z up).

### B-06 Skid (qty 2)

- Interfaces: 2 x 3.4 mm vertical holes at x = +/-14 mm (to bottom plate holes at (+/-14, +/-27))
- Interchangeable between positions: **yes**. Evidence: 2 App::Link placements of ONE body 'Skid': pure translations to y = +/-27 mm, no rotation, no mirror. Profile symmetric about its midpoint (sketch check: True).
- Handed / mirrored: not handed; left and right skid are the same part
- Print orientation (PROPOSED, not slicer-checked): Foot down as modelled (Z up); the 4 x 5 mm end bevels lean 38.7 degrees from vertical (printability not assessed).

### B-07 BatteryTray (qty 1)

- Interfaces: none measurable from mesh (no holes modelled)
- Interchangeable between positions: **n/a (single)**. Evidence: single part
- Handed / mirrored: n/a
- Print orientation (PROPOSED, not slicer-checked): not proposed (mesh only, not in master)

### B-08 SkidStrut (qty 4)

- Interfaces: none measurable from mesh (no holes modelled)
- Interchangeable between positions: **yes (4 struts congruent under rotation about Z: see drawing_verification.md)**. Evidence: mesh vertex-set comparison
- Handed / mirrored: not handed (RF/RA = LF rotated 180 deg about Z)
- Print orientation (PROPOSED, not slicer-checked): not proposed (mesh only, not in master)

