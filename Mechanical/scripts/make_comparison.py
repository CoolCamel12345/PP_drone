"""Generates comparison/ENGINEERING_COMPARISON.md from measured JSON (Blender metrics/validation + FreeCAD validation).
Scores are engineering judgement from geometry only; they are NOT analysis results."""
import json, glob, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NAME = {"A": "Compact Tactical", "B": "Modular Industrial", "C": "Aerospace Minimalist", "D": "Protective / Robust"}
FCDIR = {t: glob.glob(f"{R}/freecad/concept_{t}_*")[0] for t in "ABCD"}
M = {t: json.load(open(f"{R}/comparison/metrics_concept_{t}.json")) for t in "ABCD"}
V = {t: json.load(open(f"{R}/comparison/validation_concept_{t}.json")) for t in "ABCD"}
F = {t: json.load(open(f"{FCDIR[t]}/validation_{t}.json")) for t in "ABCD"}
def kinds(t, k):
    return sum(1 for p in M[t]["parts"] if p["kind"] == k)
SC = {  # criterion: (A, B, C, D) 1 = poor, 5 = best
 "Structural simplicity": (3, 2, 4, 2),
 "Mass potential": (3, 4, 5, 1),
 "Stiffness potential": (4, 3, 2, 4),
 "Printability": (3, 5, 4, 3),
 "Ease of assembly": (3, 3, 4, 2),
 "Electronics accessibility": (3, 5, 2, 3),
 "Maintainability": (2, 5, 3, 3),
 "Manufacturing simplicity": (3, 4, 4, 2),
 "Aesthetic quality": (5, 4, 3, 4)}
tot = [sum(v[i] for v in SC.values()) for i in range(4)]
L = []
L.append("# PP Drone Mechanical Concept Comparison (PRELIMINARY)\n")
L.append("Date: 2026-12-20. Conceptual geometry only. **No structural, aerodynamic, thermal or flight analysis was performed.** Scores below are engineering judgement from the geometry and are not validated results. All hardware dimensions are candidate/placeholder values from `BOM.md` and must be verified before any design freeze.\n")
L.append("## 1. Measured geometry data (from the generated models)\n")
L.append("Two independent models exist per concept. **Blender** = visual design intent and renders. **FreeCAD** = parametric engineering interpretation. They follow the same concept architecture but differ in layout details (section 4), so their numbers are shown separately and should not be mixed.\n")
L.append("| | A Compact Tactical | B Modular Industrial | C Aerospace Minimalist | D Protective / Robust |")
L.append("|---|---|---|---|---|")
def row(label, f):
    L.append(f"| {label} | " + " | ".join(f(t) for t in "ABCD") + " |")
row("Blender overall span L x W x H (mm, incl. props)", lambda t: " x ".join(f"{x:.0f}" for x in M[t]["span_mm"]))
row("Blender printed parts / hardware items / fasteners", lambda t: f"{V[t]['n']} printed solids / {kinds(t,'hardware')+kinds(t,'prop')} / {kinds(t,'fastener')}")
row("Blender printed mass, 100% infill upper bound (g)", lambda t: f"{M[t]['printed_mass_100pct_upper_bound_g']:.0f}")
row("Blender prop-to-prop gap (mm, min 8 target)", lambda t: f"{M[t]['checks']['prop_gap_mm']}")
row("Blender printed-structure to blade-plane clearance (mm, min 3 target)", lambda t: f"{M[t]['checks']['vertical_clearance_mm']}")
row("Blender printed meshes watertight + STL round-trip", lambda t: "pass" if V[t]["all_valid"] else "FAIL")
row("FreeCAD assembly L x W x H (mm)", lambda t: " x ".join(f"{x:.0f}" for x in F[t]["assembly_bbox_mm"]["L_W_H"]))
row("FreeCAD printed mass, 100% infill upper bound (g)", lambda t: f"{F[t]['printed_mass_upper_bound_g_PLA_1.24_100pct_infill']:.0f}")
row("FreeCAD prop-disc min gap (mm)", lambda t: f"{F[t]['checks']['prop_disc_min_gap_>=8mm']['detail']}")
row("FreeCAD printed-to-prop-disc clearance (mm)", lambda t: (lambda d: f"{d['min_mm']}" if isinstance(d, dict) else str(d))(F[t]['checks']['printed_to_prop_disc_clearance_>=3mm']['detail']))
row("FreeCAD overall validation", lambda t: "pass" if F[t]["overall_pass"] else "FAIL")
L.append("\nMasses are geometric upper bounds for printed parts only (PLA 1.24 g/cm3, 100% infill). Real prints with perimeters and sparse infill will be lighter; slicer output has not been generated. Motors, props, battery, electronics and fasteners are excluded.\n")
L.append("## 2. Qualitative scoring (1 = poor, 5 = best)\n")
L.append("| Criterion | A | B | C | D |")
L.append("|---|---|---|---|---|")
for k, v in SC.items():
    L.append(f"| {k} | {v[0]} | {v[1]} | {v[2]} | {v[3]} |")
L.append(f"| **Unweighted total (max 45)** | **{tot[0]}** | **{tot[1]}** | **{tot[2]}** | **{tot[3]}** |\n")
L.append("Basis for each score (judgement, not analysis):\n")
L.append("- **Structural simplicity:** C is a single skeletal plate plus fairings; A is two shells and a pod; B and D have the most separate load paths (plates, standoffs, clamped arms, hoops, arches).")
L.append("- **Mass potential:** C has the least printed material; D's armour, hoops and arches roughly double the printed mass of the others.")
L.append("- **Stiffness potential:** A (box-section shell with integral arms) and D (deep arms, armour) should be stiffest. B's bolted arm joints add compliance. C's 4 mm plate and cantilevered battery cradle are the stiffness risk. All unverified.")
L.append("- **Printability:** B is almost all flat parts needing no supports. A's shells and pod need supports and orientation care. D's hoops and tall legs are awkward on a small bed.")
L.append("- **Electronics accessibility:** B's top service hatch gives direct access to the FC stack. C's underslung pod needs the cover removed. A and D need shells opened.")
L.append("- **Maintainability:** B's replaceable arms and motor cassettes localise crash damage. A's integral arms mean a damaged arm scraps the deck.")
L.append("- **Aesthetic quality:** subjective. A reads as the most cohesive Anduril-inspired object; D is the most distinctive; C needs refinement of its battery cradle.\n")
L.append("## 3. Recommendation\n")
L.append("**Develop Concept B (Modular Industrial) further**, adopting visual cues from A. It has the highest total, is the only concept built from flat printable parts, and best matches the project goals: a low-cost PLA first build, easy access to the flight-controller stack, and crash damage that can be repaired by swapping one arm or motor cassette. Those goals matter more for an educational first airframe than the mass or styling advantages of the others.\n")
L.append("Caveats that must be closed before committing:\n")
L.append("1. B has the most fasteners and parts; assembly time and joint creep in printed clamp posts are unverified.")
L.append("2. B is the tallest concept; centre of gravity and the tipover/landing behaviour are unassessed.")
L.append("3. In the FreeCAD model the hatch has only 3.75 mm of plan clearance to the prop disc; this must be treated as marginal.")
L.append("4. C is the best mass-reduction reference and should inform lightening of B's plates. D's guard hoops may suit a later indoor-safety variant, but guard drag, thrust loss and vibration are not evaluated, and the hoops are weakly supported in the FreeCAD model.")
L.append("5. Nothing here is flight-approved, and no hardware fit has been verified. Real dimensions of the motor can, prop retention, FC outline and battery must replace the placeholders first.\n")
L.append("## 4. Known differences between the Blender and FreeCAD models\n")
L.append("| Concept | Difference |")
L.append("|---|---|")
L.append("| A | FreeCAD body is 104 x 48 mm (Blender 86 x 46): a 64 mm battery and 32 mm FC stack must sit in line. FreeCAD uses a battery drawer; Blender uses an underslung rear-loading pod. |")
L.append("| B | FreeCAD plates are 64 x 64 with the battery between the plates and the FC above; Blender uses 68 x 48 plates with the battery in an underslung strapped tray; in both models the FC stack sits on the top plate under the service hatch. |")
L.append("| C | FreeCAD spine up to 40 mm wide with a rail-clipped battery; Blender uses a narrow spine with a transverse dorsal battery cradle and underslung FC pod. |")
L.append("| D | FreeCAD guard inner diameter 83.5 mm (Blender 82); FreeCAD has separate deep arms, armour tub/lid and braced legs, Blender uses a one-piece plate with arms and a modular hull. |")
L.append("\nThe two sets should be reconciled into one source of truth for the selected concept (recommended: FreeCAD as master, Blender re-derived from its STEP export).\n")
L.append("## 5. Assumptions\n")
for t in "ABCD":
    L.append(f"**Concept {t} (Blender):**")
    for a in M[t].get("assumptions", []):
        L.append(f"- {a}")
L.append("\nSee `Mechanical/design_notes/freecad_notes_[A-D].md` for the FreeCAD assumptions and deviations.")
open(f"{R}/comparison/ENGINEERING_COMPARISON.md", "w").write("\n".join(L) + "\n")
print("comparison written; totals", tot)
