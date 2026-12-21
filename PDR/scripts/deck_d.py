"""Primary design block: Mechanical/Concept_B_CAD (new full FreeCAD assembly)."""
import json, os
from deck_common import *

CAD = os.path.join(ROOT, "Mechanical", "Concept_B_CAD")
CR = os.path.join(CAD, "renders")
CD = os.path.join(CAD, "drawings")
SRC = "Source: Mechanical/Concept_B_CAD (docs/BOM_ConceptB_CAD.md, INSPECTION.md, DESIGN_CHANGES.md, VERIFICATION.md). Geometric checks only; purchased parts are placeholders; not analysed, not released."
SHEETS = [("CB-00", "Overall assembly"), ("CB-01", "Bottom plate"), ("CB-02", "Top plate"), ("CB-03", "Hatch"), ("CB-04", "Arm"),
          ("CB-05", "Motor cassette"), ("CB-06", "Arm clamp plate"), ("CB-07", "Landing strut"), ("CB-08", "Skid"), ("CB-09", "Battery tray")]
FILES = {k: f for k, f in [(x[0], [n for n in os.listdir(CD) if n.startswith(x[0]) and n.endswith("dark_1920x1080.png")][0]) for x in SHEETS]}


def build_primary(deck):
    s = std(deck, "03  Primary design: Concept B CAD assembly", "Primary design: complete parametric FreeCAD assembly", "concept", SRC)
    mark(deck, s, "primary")
    s.image(os.path.join(CR, "ConceptB_CAD_01_hero_assembled.png"), CM, 1.25, 8.3, 4.67, fit="contain", crop=(0, 34, 1920, 1080))
    panel(s, 9.0, 1.3, 3.83, 4.62, "Key figures (millimetres)")
    rows = [["Motor spacing, adjacent / diagonal", "93.4 / 132.1"], ["Prop span (swept discs)", "169.9"], ["Plates L \u00d7 W \u00d7 t", "82 \u00d7 58 \u00d7 3"],
            ["Arm L \u00d7 W \u00d7 t", "69.04 \u00d7 15 \u00d7 6"], ["Envelope height", "74.8"], ["Printed mass bound (22 parts)", "109.7 g"], ["Modelled total, excl. fasteners/wires", "222.9 g"]]
    s.table(9.12, 1.65, [2.3, 1.3], rows, size=9, header=False, pad=0.05)
    bullets(s, 9.12, 4.35, 3.6, 1.55, ["23 native part files and 1 assembly: 118 solids, 117 fixed joints.", "Single master parameter source, written into every file.", dict(text="Purchased parts are placeholder envelopes.", color=AMBER)], size=9, after=3)
    s.text(CM, 6.05, 12.33, 0.95, [dict(text="Built on 2026-12-20 as the primary Concept B design on the project lead's instruction. Design changes against the earlier FreeCAD master are proposed, not approved, and are listed on the next slides. Not structurally analysed, no tolerances, not manufacturing-ready.", color=TXT, after=3),
                                    dict(text="The PDR drawings B-01 to B-08 and the integration renders (slides {#intmap} to {#intverify}) were made from the earlier master and still need regenerating for this assembly.", color=AMBER)], size=9.8)

    s = std(deck, "03  Primary design: Concept B CAD assembly", "Exploded assembly: every part is its own component", "concept", SRC)
    mark(deck, s, "cadexp")
    s.image(os.path.join(CR, "ConceptB_CAD_02_exploded.png"), CM, 1.25, 8.6, 4.84, fit="contain", crop=(0, 34, 1920, 1080))
    panel(s, 9.3, 1.3, 3.53, 5.65, "Structure")
    bullets(s, 9.43, 1.62, 3.3, 5.3, ["Native Assembly workbench: grounded chassis, 117 fixed joints, 118 links.", "A hidden exploded configuration driven by one parameter, explode_factor (diagonal 251.6 to 436.8 mm).",
                                       "Each printed part is a separate PartDesign body in its own file, with named features and a Params spreadsheet.", "Hardware (M3 and M2 screws, nuts) is modelled and placed at hole centres.",
                                       dict(text="Not tested: opening in the FreeCAD GUI, other CAD packages, slicing.", color=AMBER)], size=9.5, after=5)

    s = std(deck, "03  Primary design: Concept B CAD assembly", "Design changes against the earlier master, and what each one costs", "mix", SRC + " All changes proposed, not approved.")
    mark(deck, s, "cadchg")
    rows = [["#", "Change", "Reason", "Cost"],
            ["1", "Plates 64 \u00d7 64 to 82 \u00d7 58 mm, chamfered", "Room for tray posts, FC posts and the arm clamp pattern", "More printed mass"],
            ["2", "Plate gap 21 to 6 mm; arms clamped between plates", "Old spacing left arms unsupported and was not tied to a hole pattern", "Battery can no longer sit between plates"],
            ["3", "Battery in an underslung strapped tray", "Only placement that fits a 64 \u00d7 28 \u00d7 20 mm pack with a 6 mm gap; matches the Blender concept", "Height about 75 mm (spec quoted 28 mm); lead and strap routing open"],
            ["4", "Arm width 12 to 15 mm", "M3 clamp holes, nut traps, lead groove with 1.6 mm walls", "More mass"],
            ["5", "Cassette 26 to 36 mm, bolt pitch 19 to 28 mm", "Two M3 cassette bolts clear of the 16 mm M2 pattern and 7 mm bore", ""],
            ["6", "Hatch 39.2 mm square, top below the prop disc", "Earlier hatch overlapped the clamp plates and the prop plane", "0.5 mm to AIO, 0.96 mm to clamp plates"],
            ["7", "Skids plus 4 identical struts; strut flange doubles as arm clamp plate", "Removes separate leg fasteners", "Strut coupled to the arm clamp bolts; cantilevered flange"],
            ["8", "Cable routing: lead groove, pocket under motor, tie slots", "Lead path verified with a rigid-tube test", "Bundle size assumed"],
            ["9", "Clamp screws M3\u00d718 to M3\u00d720", "Thread engagement through the plate stack", ""]]
    s.table(CM, 1.3, [0.4, 4.2, 4.6, 3.13], rows, size=9, pad=0.055, maxh=4.6)
    s.text(CM, 6.0, W - 2 * CM, 0.95, [dict(text="Total effect: printed mass bound 77.2 g to 109.7 g; modelled total 222.9 g, above the 137 to 178 g mass budget used earlier in this review.", color=AMBER, after=3),
                                         dict(text="The three battery placements in the project (spec top-mounted, Blender underslung, earlier FreeCAD between plates) are now reduced to one; confirm with the project lead (R-14).", color=MUTED)], size=10)

    s = std(deck, "03  Primary design: Concept B CAD assembly", "Printed-part schedule and print readiness", "concept", SRC + " Mass = 1.24 g/cm3 \u00d7 volume, 100% infill upper bound, not slicer output.")
    mark(deck, s, "cadsched")
    rows = [["ID", "Part", "Qty", "Mass each (g)", "Notes", "Readiness"],
            ["CB01", "Bottom plate", "1", "16.47", "Spacer bosses, battery-lead window", cell("Fit-check print", GREEN)],
            ["CB02", "Top plate", "1", "15.28", "FC posts, cable window, tray access holes", cell("Fit-check print", GREEN)],
            ["CB03", "Hatch", "1", "7.65", "0.96 mm to clamp plates; thin walls", cell("Fit-check print", GREEN)],
            ["CB04", "Arm", "4", "6.53", "Clamped PLA joint; 1.6 mm walls round lead groove", cell("Needs engineering", RED)],
            ["CB05", "Motor cassette", "4", "2.37", "16 mm M2 pattern, 7 mm bore", cell("Fit-check print", GREEN)],
            ["CB06", "Arm clamp plate", "4", "0.33", "Nut traps shared with strut", cell("Fit-check print", GREEN)],
            ["CB07", "Landing strut", "4", "2.13", "Flange cantilevered past plate edge", cell("Needs engineering", RED)],
            ["CB08", "Skid", "2", "4.70", "84 \u00d7 12 \u00d7 4 mm", cell("Fit-check print", GREEN)],
            ["CB09", "Battery tray", "1", "15.41", "0.3 mm floor gap to pack: check tolerance", cell("Fit-check print", GREEN)]]
    s.table(CM, 1.3, [0.7, 1.8, 0.5, 1.3, 5.6, 2.43], rows, size=9.5, pad=0.06, maxh=4.2)
    s.text(CM, 5.6, W - 2 * CM, 1.35, [dict(text="Fit-check print means a PLA print to check geometry and clearances, with no load and no flight. It does not mean the part is released.", color=TXT, after=4),
                                         dict(text="Purchased placeholders: motor, prop (swept disc), battery, AIO (outline unpublished), XT30 lead, capacitor. Fastener lengths and supplier are assumptions; heat-set inserts are unselected.", color=AMBER, after=4),
                                         dict(text="Full list with volumes: Mechanical/Concept_B_CAD/docs/BOM_ConceptB_CAD.xlsx (does not replace the project BOM).", color=MUTED)], size=9.8)

    s = std(deck, "03  Primary design: Concept B CAD assembly", "Inspection: no interference, tight clearances, access limits", "est", SRC)
    mark(deck, s, "cadinsp")
    rows = [["Check", "Result", "Caveat"],
            ["Interference, 118 solids", cell("0 overlapping pairs; 38 designed face contacts", GREEN), "Zero overlap is not proof of fit"],
            ["Battery to tray", "0.5 mm per side, 0.3 mm floor", "Candidate pack size; swell and shrink-wrap unknown"],
            ["Hatch to AIO", "0.5 mm", "AIO outline and height are placeholders"],
            ["Hatch to clamp plates (\u00d74)", cell("0.96 mm", AMBER), "First thing to check on a fit print"],
            ["Hatch to prop disc", "3.26 mm plan; 10.6 mm minimum in 3D", "Earlier master: 3.75 mm with vertical overlap. Real prop and flow not assessed"],
            ["Motor and fastener alignment", "0.000 mm", "By construction, not a measurement; printed holes will shrink"],
            ["Cable paths (rigid-tube test)", "Motor leads 77.9 mm and battery lead 35.7 mm clear", "Bundle diameters assumed; connectors and strain relief not modelled"],
            ["Fastener access", cell("FC and 16 motor M2 screws blocked in the assembled state", RED), "Hatch off for the FC; cassette off for a motor swap"],
            ["Tool", cell("M3 socket needs 2.5 mm hex; BOM lists 1.5 mm", AMBER), "Resolve against the delivered fasteners"],
            ["Disassembly", "Complete sequence found by automatic access test", "Feasibility only; wiring not considered"]]
    s.table(CM, 1.3, [2.6, 4.6, 5.13], rows, size=9, pad=0.055, maxh=4.9)
    s.text(CM, 6.35, W - 2 * CM, 0.65, "Verified in a fresh process: all 236 links resolve, 23 parts reopen as single valid solids, STEP re-import volume error 0.0%, STL watertight (volume error 0.2% or less), explode and hide toggles work. A parameter change (motor spacing 46.7 to 50.7 mm) rebuilt cleanly in a scratch copy; editing only the assembly file's parameters does not change part geometry.", size=9, color=MUTED)

    s = std(deck, "03  Primary design: Concept B CAD assembly", "Mass growth erodes the thrust margin (screening only)", "est",
            "Arithmetic on the scaled screening thrust (propulsion_screening.json): total maximum thrust 302.4 gf at 11.1 V and 389.7 gf at 12.6 V, scaled from one published datum for a different prop and voltage. Mass 222.9 g from the CAD BOM excludes fasteners, wires, solder and strap.")
    mark(deck, s, "cadmass")
    rows = [["Case", "Mass (g)", "Hover thrust per motor (gf)", "T/W at 11.1 V", "T/W at 12.6 V"],
            ["Earlier mass budget, low", "137.5", "34", "2.20", "2.83"],
            ["Earlier mass budget, high", "178.4", "45", "1.70", "2.18"],
            [cell("Concept B CAD, modelled total", WHITE, True), cell("222.9", WHITE, True), cell("56", WHITE, True), cell("1.36", AMBER, True), cell("1.75", AMBER, True)]]
    s.table(CM, 1.4, [3.6, 1.6, 3.2, 1.9, 2.03], rows, size=11, pad=0.09)
    panel(s, CM, 3.3, 6.0, 3.65, "Reading", tcolor=AMBER)
    bullets(s, CM + 0.14, 3.62, 5.75, 3.3, ["The new geometry is about 45 g heavier than the 178 g upper estimate, mostly from larger plates, wider arms, struts and the tray.", "Thrust-to-weight falls below the usual 2:1 rule of thumb at the lower voltage, on low-confidence scaling.",
                                              "Fasteners, wires, solder and strap are not yet in the mass, so the real number will be higher."], size=10, after=6)
    panel(s, 6.83, 3.3, 6.0, 3.65, "Actions", tcolor=CYAN)
    bullets(s, 6.97, 3.62, 5.75, 3.3, ["Thrust-stand test on the exact motor and prop, as already required (risk R-04).", "Lightening pass on plates and arms with the slicer mass (25 to 40% infill), and re-check CG.",
                                         "Re-baseline the simulation to the measured mass (risk R-02).", "Treat this as a design-review item for the project lead before any purchase beyond stage 1."], size=10, after=6)
    return deck


def build_cad_appendix(deck):
    for i, (pid, name) in enumerate(SHEETS, 1):
        s = deck.slide()
        s.notes = f"{pid} {name}: Concept_B_CAD drawing sheet, dark theme. White A3 PDF: Mechanical/Concept_B_CAD/drawings/ConceptB_CAD_Drawings_A3.pdf."
        s.image(os.path.join(CD, FILES[pid]), 0, 0, W, H, fit="contain")
        mark(deck, s, "cad_" + pid.replace("-", ""))
        s.text(W - 3.4, 7.27, 3.3, 0.15, f"Appendix A{i}  |  Concept_B_CAD  |  slide {len(deck.slides)}", size=7, color=MUTED, align="r")
    return deck
