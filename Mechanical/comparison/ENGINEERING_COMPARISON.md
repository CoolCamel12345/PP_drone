# PP Drone Mechanical Concept Comparison (PRELIMINARY)

Date: 2026-12-20. Conceptual geometry only. **No structural, aerodynamic, thermal or flight analysis was performed.** Scores below are engineering judgement from the geometry and are not validated results. All hardware dimensions are candidate/placeholder values from `BOM.md` and must be verified before any design freeze.

## 1. Measured geometry data (from the generated models)

Two independent models exist per concept. **Blender** = visual design intent and renders. **FreeCAD** = parametric engineering interpretation. They follow the same concept architecture but differ in layout details (section 4), so their numbers are shown separately and should not be mixed.

| | A Compact Tactical | B Modular Industrial | C Aerospace Minimalist | D Protective / Robust |
|---|---|---|---|---|
| Blender overall span L x W x H (mm, incl. props) | 150 x 159 x 58 | 153 x 162 x 71 | 135 x 105 x 50 | 189 x 189 x 66 |
| Blender printed parts / hardware items / fasteners | 8 printed solids / 14 / 24 | 18 printed solids / 17 / 24 | 12 printed solids / 11 / 30 | 18 printed solids / 14 / 28 |
| Blender printed mass, 100% infill upper bound (g) | 88 | 75 | 44 | 163 |
| Blender prop-to-prop gap (mm, min 8 target) | 14.0 | 16.84 | 9.5 | 22.5 |
| Blender printed-structure to blade-plane clearance (mm, min 3 target) | 3.5 | 17.5 | 14.83 | 5.5 |
| Blender printed meshes watertight + STL round-trip | pass | pass | pass | pass |
| FreeCAD assembly L x W x H (mm) | 167 x 167 x 51 | 170 x 170 x 62 | 180 x 162 x 54 | 190 x 190 x 90 |
| FreeCAD printed mass, 100% infill upper bound (g) | 77 | 77 | 65 | 241 |
| FreeCAD prop-disc min gap (mm) | 14.0 | 16.9 | 9.5 | 22.5 |
| FreeCAD printed-to-prop-disc clearance (mm) | 5.9 | 3.75 | 5.3 | 3.5 |
| FreeCAD overall validation | pass | pass | pass | pass |

Masses are geometric upper bounds for printed parts only (PLA 1.24 g/cm3, 100% infill). Real prints with perimeters and sparse infill will be lighter; slicer output has not been generated. Motors, props, battery, electronics and fasteners are excluded.

## 2. Qualitative scoring (1 = poor, 5 = best)

| Criterion | A | B | C | D |
|---|---|---|---|---|
| Structural simplicity | 3 | 2 | 4 | 2 |
| Mass potential | 3 | 4 | 5 | 1 |
| Stiffness potential | 4 | 3 | 2 | 4 |
| Printability | 3 | 5 | 4 | 3 |
| Ease of assembly | 3 | 3 | 4 | 2 |
| Electronics accessibility | 3 | 5 | 2 | 3 |
| Maintainability | 2 | 5 | 3 | 3 |
| Manufacturing simplicity | 3 | 4 | 4 | 2 |
| Aesthetic quality | 5 | 4 | 3 | 4 |
| **Unweighted total (max 45)** | **29** | **35** | **31** | **24** |

Basis for each score (judgement, not analysis):

- **Structural simplicity:** C is a single skeletal plate plus fairings; A is two shells and a pod; B and D have the most separate load paths (plates, standoffs, clamped arms, hoops, arches).
- **Mass potential:** C has the least printed material; D's armour, hoops and arches roughly double the printed mass of the others.
- **Stiffness potential:** A (box-section shell with integral arms) and D (deep arms, armour) should be stiffest. B's bolted arm joints add compliance. C's 4 mm plate and cantilevered battery cradle are the stiffness risk. All unverified.
- **Printability:** B is almost all flat parts needing no supports. A's shells and pod need supports and orientation care. D's hoops and tall legs are awkward on a small bed.
- **Electronics accessibility:** B's top service hatch gives direct access to the FC stack. C's underslung pod needs the cover removed. A and D need shells opened.
- **Maintainability:** B's replaceable arms and motor cassettes localise crash damage. A's integral arms mean a damaged arm scraps the deck.
- **Aesthetic quality:** subjective. A reads as the most cohesive Anduril-inspired object; D is the most distinctive; C needs refinement of its battery cradle.

## 3. Recommendation

**Develop Concept B (Modular Industrial) further**, adopting visual cues from A. It has the highest total, is the only concept built from flat printable parts, and best matches the project goals: a low-cost PLA first build, easy access to the flight-controller stack, and crash damage that can be repaired by swapping one arm or motor cassette. Those goals matter more for an educational first airframe than the mass or styling advantages of the others.

Caveats that must be closed before committing:

1. B has the most fasteners and parts; assembly time and joint creep in printed clamp posts are unverified.
2. B is the tallest concept; centre of gravity and the tipover/landing behaviour are unassessed.
3. In the FreeCAD model the hatch has only 3.75 mm of plan clearance to the prop disc; this must be treated as marginal.
4. C is the best mass-reduction reference and should inform lightening of B's plates. D's guard hoops may suit a later indoor-safety variant, but guard drag, thrust loss and vibration are not evaluated, and the hoops are weakly supported in the FreeCAD model.
5. Nothing here is flight-approved, and no hardware fit has been verified. Real dimensions of the motor can, prop retention, FC outline and battery must replace the placeholders first.

## 4. Known differences between the Blender and FreeCAD models

| Concept | Difference |
|---|---|
| A | FreeCAD body is 104 x 48 mm (Blender 86 x 46): a 64 mm battery and 32 mm FC stack must sit in line. FreeCAD uses a battery drawer; Blender uses an underslung rear-loading pod. |
| B | FreeCAD plates are 64 x 64 with the battery between the plates and the FC above; Blender uses 68 x 48 plates with the battery in an underslung strapped tray; in both models the FC stack sits on the top plate under the service hatch. |
| C | FreeCAD spine up to 40 mm wide with a rail-clipped battery; Blender uses a narrow spine with a transverse dorsal battery cradle and underslung FC pod. |
| D | FreeCAD guard inner diameter 83.5 mm (Blender 82); FreeCAD has separate deep arms, armour tub/lid and braced legs, Blender uses a one-piece plate with arms and a modular hull. |

The two sets should be reconciled into one source of truth for the selected concept (recommended: FreeCAD as master, Blender re-derived from its STEP export).

## 5. Assumptions

**Concept A (Blender):**
- Hardware envelopes are candidate/placeholder values (BOM.md)
- Prop blade plane estimated 17.5 mm above motor base; real hub/shaft retention unverified
- Mass shown is a 100%-infill geometric upper bound; no slicer or structural analysis run
**Concept B (Blender):**
- Arms, cassettes, plates are independent printed parts; hardware dims are candidate/placeholder
- Arm clamp stack assumes 6 mm arm between two 3 mm plates; bolt lengths TBD with real print tolerances
- Mass shown is a 100%-infill geometric upper bound; no slicer or structural analysis run
**Concept C (Blender):**
- Transverse battery assumes the central corridor between prop discs is >= battery width (28 mm) - verified by clearance check
- Cantilevered battery cradle and 4 mm skeletal plate stiffness are UNVERIFIED (no analysis)
- Hardware dims are candidate/placeholder; mass is a 100%-infill geometric upper bound
**Concept D (Blender):**
- Prop guards are partial-height hoops with 2.75 mm radial tip clearance; guard drag/thrust loss and vibration NOT evaluated
- Guard clamp collar assumes a plain Ø19.9 mm motor bell; real motor can interface must be verified
- Hardware dims are candidate/placeholder; mass is a 100%-infill geometric upper bound; no structural analysis

See `Mechanical/design_notes/freecad_notes_[A-D].md` for the FreeCAD assumptions and deviations.
