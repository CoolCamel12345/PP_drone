"""Primary design block: Mechanical/Concept_B_CAD (new full FreeCAD assembly)."""
import json, os
from deck_common import *

CAD = os.path.join(ROOT, "Mechanical", "Concept_B_CAD_LW")
CR = os.path.join(CAD, "renders")
CD = os.path.join(CAD, "drawings")
SRC = "Source: Mechanical/Concept_B_CAD_LW (LIGHTWEIGHT_CHANGES.md, docs/BOM_ConceptB_CAD.md, INSPECTION.md, VERIFICATION.md). Geometric checks only; purchased parts are placeholders; not analysed, not released."
SHEETS = [("CB-00", "Overall assembly"), ("CB-01", "Bottom plate"), ("CB-02", "Top plate"), ("CB-03", "Hatch"), ("CB-04", "Arm"),
          ("CB-05", "Motor cassette"), ("CB-06", "Arm clamp plate"), ("CB-07", "Landing strut"), ("CB-09", "Battery tray")]
FILES = {k: f for k, f in [(x[0], [n for n in os.listdir(CD) if n.startswith(x[0]) and n.endswith("dark_1920x1080.png")][0]) for x in SHEETS]}


def build_primary(deck, struct=None):
    H3 = "03  Working design: lightweight Concept B"
    s = std(deck, H3, "Working design: lightweight Concept B FreeCAD assembly", "concept", SRC)
    mark(deck, s, "primary")
    s.image(os.path.join(CR, "ConceptB_CAD_01_hero_assembled.png"), CM, 1.25, 8.3, 4.67, fit="contain", crop=(0, 34, 1920, 1080))
    panel(s, 9.0, 1.3, 3.83, 4.62, "Key figures (millimetres)")
    rows = [["Motor spacing, adjacent / diagonal", "93.4 / 132.1"], ["Prop span (swept discs)", "169.9"], ["Plates L \u00d7 W \u00d7 t", "82 \u00d7 58 \u00d7 2.4"],
            ["Arm L \u00d7 root W \u00d7 t", "69.04 \u00d7 15 \u00d7 6"], ["Envelope height", "71.4"], ["Printed mass bound (21 parts)", "81.4 g"], ["Modelled total, published masses", "196.6 g"]]
    s.table(9.12, 1.65, [2.3, 1.3], rows, size=9, header=False, pad=0.05)
    bullets(s, 9.12, 4.35, 3.6, 1.55, ["Built from the master parameter file; 8 printed part types, 21 printed instances.", "Honeycomb plates and tray, I-section arms, no skids.", dict(text="Purchased parts and strap are placeholder envelopes.", color=AMBER)], size=9, after=3)
    s.text(CM, 6.05, W - 2 * CM, 0.95, [dict(text="Chosen by the project lead on 2026-12-21 as the working design (Mechanical/Concept_B_CAD_LW). All changes against the first Concept B CAD are proposed, not approved. Not structurally analysed beyond the screening on slide {#cadstruct}; no print test; not manufacturing-ready.", color=TXT, after=3),
                                    dict(text="Printed bound 81.4 g assumes 100% infill and is an upper bound; the 196.6 g total uses published masses for motors, battery, AIO and XT30 and 1 g per strap, and excludes fasteners, wires and solder.", color=AMBER)], size=9.5)

    s = std(deck, H3, "Exploded assembly: every part is its own component", "concept", SRC)
    mark(deck, s, "cadexp")
    s.image(os.path.join(CR, "ConceptB_CAD_02_exploded.png"), CM, 1.25, 8.6, 4.84, fit="contain", crop=(0, 34, 1920, 1080))
    panel(s, 9.3, 1.3, 3.53, 5.65, "Structure")
    bullets(s, 9.43, 1.62, 3.3, 5.3, ["Native Assembly workbench: grounded chassis, fixed joints, one hidden exploded configuration.", "Each printed part is its own PartDesign body and file; STEP exports of every part and the assembly are in the CAD folder for SolidWorks.",
                                       "Motor and cassette are a service module: two M3 screws free it from the arm, so the motor M2 screws are fitted on the bench.",
                                       dict(text="Not tested: other CAD packages, slicing.", color=AMBER)], size=9.5, after=5)

    s = std(deck, H3, "Changes against the first Concept B CAD, and what each costs", "mix", SRC + " All changes proposed, not approved.")
    mark(deck, s, "cadchg")
    rows = [["#", "Change", "Reason", "Cost / risk"],
            ["1", "Skids removed; each strut ends in a 12 \u00d7 10 mm foot pad", "Saves 9.4 g and 8 fasteners", "Four-point stance on a 63 mm square; ground clearance under tray 6 mm"],
            ["2", "Arm: concave taper 15 to 10 mm, regained to 12 mm at the outer bolt; I-section (1.6 mm flanges, 2.4 mm web) over r = 55 to 76 mm", "Arm 6.53 to 5.31 g each", "Thin PLA; bridges of 5 mm; thin wall where groove meets taper (about 0.8 mm)"],
            ["3", "Plates 3.0 to 2.4 mm with clipped honeycomb, 1.2 mm border, solid rings round bolts and clamp bands", "Bottom 16.5 to 8.4 g, top 15.3 to 9.1 g", "Ribs 1.4 to 1.6 mm; no stress analysis beyond screening"],
            ["4", "Battery tray: 1.2 mm floor and walls, clipped honeycomb floor, hollow posts", "15.4 to 8.1 g", "Pack rests on 1.6 mm ribs; strap zones solid"],
            ["5", "Strap modelled (placeholder, 1.5 mm assumed) through the existing slots", "Closes the unmodelled strap (R-18)", "Real strap thickness unknown"],
            ["6", "Cosmetic three-blade prop models for viewing only", "Visual", "Not a fit or performance model"],
            ["7", "Structural-screening fixes (applied on judgement): strut leg 7 \u00d7 10 mm, flange out to 16.5 mm and 4.4 mm thick (+4.6 g total), bottom-plate border 1.6 mm, arm groove 2.6 mm at 4.0 mm offset, I-channel from r = 57 mm", "Strut margin and thin-wall fixes from screening", "+6.1 g printed; strut to be printed on its side; not FE-verified"]]
    s.table(CM, 1.3, [0.4, 4.6, 3.6, 3.73], rows, size=8.5, pad=0.05, maxh=4.6)
    s.text(CM, 6.2, W - 2 * CM, 1.0, [dict(text="Net effect: printed bound 109.7 g to 81.4 g (-26%). The first Concept B CAD, the earlier FreeCAD master and the Blender layout are all superseded by this design and kept only for reference.", color=AMBER, after=3),
                                         dict(text="The strut flange still doubles as the arm clamp plate, so a strut load goes through the clamp bolts (to be checked on the structural slide).", color=MUTED)], size=10)

    s = std(deck, H3, "Printed-part schedule and print readiness", "concept", SRC + " Mass = 1.24 g/cm3 \u00d7 volume, 100% infill upper bound, not slicer output.")
    mark(deck, s, "cadsched")
    rows = [["ID", "Part", "Qty", "Mass each (g)", "Notes", "Readiness"],
            ["CB01", "Bottom plate", "1", "8.37", "2.4 mm honeycomb; solid rings and clamp bands", cell("Fit-check print", GREEN)],
            ["CB02", "Top plate", "1", "9.12", "Honeycomb outside the hatch footprint", cell("Fit-check print", GREEN)],
            ["CB03", "Hatch", "1", "7.65", "0.96 mm to clamp plates; thin walls", cell("Fit-check print", GREEN)],
            ["CB04", "Arm", "4", "5.31", "Tapered I-section; clamped PLA joint", cell("Needs engineering", RED)],
            ["CB05", "Motor cassette", "4", "2.37", "9 mm M2 pattern, 7 mm bore", cell("Fit-check print", GREEN)],
            ["CB06", "Arm clamp plate", "4", "0.33", "Nut traps shared with strut", cell("Fit-check print", GREEN)],
            ["CB07", "Landing strut", "4", "2.50", "Foot pad; flange cantilevered past plate edge", cell("Needs engineering", RED)],
            ["CB09", "Battery tray", "1", "8.08", "Honeycomb floor, hollow posts, 1.2 mm walls", cell("Fit-check print", GREEN)]]
    s.table(CM, 1.3, [0.7, 1.8, 0.5, 1.3, 5.6, 2.43], rows, size=9.5, pad=0.06, maxh=4.0)
    s.text(CM, 5.45, W - 2 * CM, 1.5, [dict(text="Fit-check print means a PLA print to check geometry and clearances, with no load and no flight. It does not mean the part is released. CB08 (skid) no longer exists.", color=TXT, after=4),
                                         dict(text="Purchased placeholders: motor, prop (swept disc), battery, AIO (outline unpublished), XT30 lead, capacitor, strap. Fastener lengths and supplier are assumptions; the CAD fastener set weighs 6 g in nylon, about 15 g in aluminium or 43 g in steel; the project lead chose aluminium for most fasteners and off-the-shelf nylon screws only.", color=AMBER, after=4),
                                         dict(text="Full list: Mechanical/Concept_B_CAD_LW/docs/BOM_ConceptB_CAD.xlsx (does not replace the project BOM).", color=MUTED)], size=9.8)

    s = std(deck, H3, "Inspection: no interference, tight clearances, access limits", "est", SRC + " Cable-path test was not re-run for this variant (too slow with the honeycomb plates): the cable result is from the first CAD.")
    mark(deck, s, "cadinsp")
    rows = [["Check", "Result", "Caveat"],
            ["Interference, all solids", cell("0 overlapping pairs", GREEN), "Zero overlap is not proof of fit"],
            ["Battery to tray", "0.5 mm per side, 0.3 mm floor", "Candidate pack size; swell and shrink-wrap unknown"],
            ["Hatch to AIO", "0.5 mm", "AIO outline and height are placeholders"],
            ["Hatch to clamp plates (\u00d74)", cell("0.96 mm", AMBER), "First thing to check on a fit print"],
            ["Hatch to prop disc", "3.26 mm plan; 11.1 mm minimum in 3D", "Real prop and flow not assessed"],
            ["Tray to ground", "6.0 mm", "Struts end in pads; no skids"],
            ["Motor M2 screws (16)", "Under the arm: fitted on the bench", "Motor swap = remove cassette (2 M3 screws); closes R-17"],
            ["FC M2 screws", "Reached after removing the hatch", "By design; hatch is the access cover"],
            ["Tool", cell("M3 socket needs 2.5 mm hex; BOM lists 1.5 mm", AMBER), "Correct the BOM tool line"],
            ["Cable paths", cell("Not re-run for this variant", AMBER), "First CAD: 77.9 mm motor path vs 120 mm lead, clear"]]
    s.table(CM, 1.3, [2.6, 4.6, 5.13], rows, size=9, pad=0.055, maxh=4.9)
    s.text(CM, 6.35, W - 2 * CM, 0.65, "Verified in a fresh process: links resolve, parts reopen as single valid solids, STEP re-import and STL checks pass (docs/VERIFICATION.md). A joint-frame parameter change rebuilt cleanly in a scratch copy; editing only the assembly file's parameters does not change part geometry.", size=9, color=MUTED)

    s = std(deck, H3, "Mass and thrust margin (screening, not validated)", "est",
            "Sources: reports/simulation_rebaseline_2026-12-21.md and reports/propulsion_margin_2026-12-21.md. No published thrust data exists for this motor and prop on 3S: two independent estimates disagree by up to 1.8\u00d7, and a thrust-stand test is required before any figure is relied on.")
    mark(deck, s, "cadmass")
    rows = [["Mass case", "Mass (g)", "T/W, estimate (a) 302 gf total", "T/W, estimate (b) nominal 540 gf total"],
            ["Printed 25% infill + 6 g hardware", "139.5", "2.17", "3.87"],
            ["Printed 40% infill + 8 g hardware", "155.8", "1.94", "3.47"],
            ["CAD, 100% infill, published masses", "196.6", "1.54", "2.74"],
            ["100% infill, 8 g hardware", "201", "1.50", "2.69"],
            [cell("100% infill, CAD fasteners in steel", WHITE, True), cell("239.8", WHITE, True), cell("1.26", AMBER, True), cell("2.25", AMBER, True)]]
    s.table(CM, 1.4, [4.0, 1.4, 3.5, 3.43], rows, size=10.5, pad=0.08)
    panel(s, CM, 3.75, 6.0, 3.2, "Reading", tcolor=AMBER)
    bullets(s, CM + 0.14, 4.07, 5.75, 2.85, ["The old simulation used 350 g; the real aircraft is likely 140 to 200 g.", "Fasteners: steel would add 43 g, aluminium about 15 g (chosen, most places), nylon 6 g (off-the-shelf screws only).",
                                               "The existing control gains stay stable across 32 runs, but a 0.7 rad/s kick needed rescaled gains to settle within 2 s at the heaviest case."], size=10, after=6)
    panel(s, 6.83, 3.75, 6.0, 3.2, "Actions", tcolor=CYAN)
    bullets(s, 6.97, 4.07, 5.75, 2.85, ["Thrust-stand test on the exact motor and prop (R-04, R-19) before relying on any T/W.", "Weigh the real aluminium and nylon fasteners; update the mass table.",
                                          "Adopt a measured-mass simulation baseline after weighing (R-02).", "Slice for real infill mass; 25 to 40% may be optimistic for 1.2 to 2.4 mm walls."], size=10, after=6)

    # structural screening slide: content comes from PDR/supporting/structural_slide.json (written from reports/structural after review)
    import json as _json
    sp = os.path.join(ROOT, "PDR", "supporting", "structural_slide.json")
    s = std(deck, H3, "Structural screening: printed parts (screening level)", "est",
            "Source: reports/structural/structural_screening_2026-12-21.md. Screening-level analysis of a concept model; PLA properties from cited data, FDM anisotropy derated; not a certification and not a flight-readiness claim.")
    mark(deck, s, "cadstruct")
    if os.path.exists(sp):
        J = _json.load(open(sp))
        rows = [["Part / load case", "Result", "Margin", "Recommendation"]] + [[r[0], r[1], r[2], r[3]] for r in J["rows"]]
        s.table(CM, 1.3, [3.0, 3.6, 1.5, 4.23], rows, size=9, pad=0.055, maxh=4.6)
        s.text(CM, 6.0, W - 2 * CM, 0.95, [dict(text=J["note"], color=AMBER, after=3)], size=9.8)
    else:
        s.text(CM, 1.6, W - 2 * CM, 1.0, "Structural screening not yet complete when this deck was built.", color=AMBER, size=14)
    return deck


def build_cad_appendix(deck):
    for i, (pid, name) in enumerate(SHEETS, 1):
        s = deck.slide()
        s.notes = f"{pid} {name}: Concept_B_CAD drawing sheet, dark theme. White A3 PDF: Mechanical/Concept_B_CAD/drawings/ConceptB_CAD_Drawings_A3.pdf."
        s.image(os.path.join(CD, FILES[pid]), 0, 0, W, H, fit="contain")
        mark(deck, s, "cad_" + pid.replace("-", ""))
        s.text(W - 3.4, 7.27, 3.3, 0.15, f"Appendix A{i}  |  Concept_B_CAD  |  slide {len(deck.slides)}", size=7, color=MUTED, align="r")
    return deck
