"""Mechanical detail block (inserted after slide 'CAD status') and part-drawing appendix."""
import json, os
from deck_common import *

MAN = json.load(open(os.path.join(PDR, "mechanical", "drawings", "manifest.json")))
SHEETS = MAN["sheets"]
FIG = DIA


def build_mech(deck):
    # --- design basis: the two models
    s = std(deck, "03  Mechanical detail: printed parts", "Earlier Concept B geometries (both superseded)", "mix",
            "Figure 13 (PDR/figures/diagrams/13_layout_comparison.png) and supporting/mechanical/blender_vs_freecad_B.md. Choice of master is a design decision (R-14) and is not approved.")
    mark(deck, s, "layout")
    s.chip(8.9, 0.25, "SUPERSEDED BY CONCEPT_B_CAD", AMBER)
    s.image(os.path.join(FIG, "13_layout_comparison.png"), CM, 1.25, 12.33, 5.75, fit="contain")

    # --- modularity
    s = std(deck, "03  Mechanical detail: printed parts", "Modularity: 6 unique printed parts make 13 instances", "concept",
            "Counts come from the FreeCAD model hole features and App::Link placements (rotation or translation only, no mirroring). Hole counts are not a bill of fasteners.")
    mark(deck, s, "modular")
    earlier(s)
    s.image(os.path.join(FIG, "12_modularity.png"), CM, 1.25, 12.33, 5.75, fit="contain")

    # --- part schedule
    s = std(deck, "03  Mechanical detail: printed parts", "Printed-part schedule: every dimension in millimetres", "concept",
            "Source: PDR/mechanical/drawings/manifest.json (FreeCAD BRep). Mass = 1.24 g/cm3 x BRep volume, a 100%-infill upper bound, not slicer output. B-07 and B-08 are measured from the Blender mesh only.")
    mark(deck, s, "schedule")
    earlier(s)
    rows = [["ID", "Part", "Qty", "Size X \u00d7 Y \u00d7 Z (mm)", "Mass bound each (g)", "Key interfaces", "Source"]]
    key = {"B-01": "8\u00d7 \u00d83.4 clamp, 4\u00d7 \u00d83.4 skid, 2 strap slots, 2 battery rails",
           "B-02": "8\u00d7 \u00d83.4 clamp, 4 FC posts (26 mm pattern, placeholder), hatch lugs",
           "B-03": "2\u00d7 \u00d83.4 lug bolts, vents, FC cover",
           "B-04": "2\u00d7 \u00d87 clamp post, 2\u00d7 \u00d83.4 cassette bolts (19 mm pitch)",
           "B-05": "2\u00d7 \u00d83.4 to arm, 4\u00d7 \u00d82.2 motor (9 \u00d7 9 mm, placeholder)",
           "B-06": "2\u00d7 \u00d83.4 bolts to bottom plate",
           "B-07": "strap slots; no hole data", "B-08": "no hole data"}
    for sh in SHEETS:
        bb = sh["bbox_size_mm"]
        src = "FreeCAD master" if sh["part_id"] not in ("B-07", "B-08") else cell("Blender mesh only", AMBER)
        rows.append([sh["part_id"], sh["title"].title(), str(sh["qty"]), f"{bb[0]:g} \u00d7 {bb[1]:g} \u00d7 {bb[2]:g}",
                     f"{sh['mass_bound_g']:.2f}", key.get(sh["part_id"], "-"), src])
    s.table(CM, 1.3, [0.6, 1.7, 0.5, 2.1, 1.3, 4.9, 1.23], rows, size=9.3, pad=0.06, maxh=4.2)
    s.text(CM, 5.7, W - 2 * CM, 1.3, [
        dict(text="Total printed mass bound, FreeCAD master (B-01 to B-06, 13 instances): 77.2 g at 100% infill. Real mass will come from the slicer.", color=TXT, after=4),
        dict(text="Hole diameters 3.4 mm (M3) and 2.2 mm (M2) are clearance assumptions. Fastener type, thread, nut or heat-set insert and bolt length are not specified in the model.", color=AMBER, after=4),
        dict(text="Complete drawings of every part: appendix B1 to B8 and PP_Drone_B_Part_Drawings.pdf (A3, printable).", color=MUTED)], size=10)

    # --- drawing index (thumbnails)
    s = std(deck, "03  Mechanical detail: printed parts", "Drawing set: eight dimensioned sheets, third-angle projection", "concept",
            "Sheets are in the appendix. Dimension colours: cyan = specified or derived; amber = depends on a PLACEHOLDER, CANDIDATE or ASSUMPTION parameter.")
    mark(deck, s, "index")
    earlier(s)
    tw, th = 2.95, 1.66
    for i, sh in enumerate(SHEETS):
        cx = CM + (i % 4) * (tw + 0.18)
        cy = 1.3 + (i // 4) * (th + 0.67)
        s.rect(cx - 0.02, cy - 0.02, tw + 0.04, th + 0.04, fill=None, line=LINE)
        s.image(os.path.join(ROOT, sh["png"]), cx, cy, tw, th, fit="contain")
        s.text(cx, cy + th + 0.06, tw, 0.2, f"{sh['part_id']}  {sh['title'].title()}  (qty {sh['qty']})", size=9.5, color=WHITE, bold=True)
        conf = "master CAD" if sh["part_id"] not in ("B-07", "B-08") else "mesh only, lower confidence"
        s.text(cx, cy + th + 0.3, tw, 0.2, f"{sh['bbox_size_mm'][0]:g} \u00d7 {sh['bbox_size_mm'][1]:g} \u00d7 {sh['bbox_size_mm'][2]:g} mm   |   {conf}", size=8.5, color=MUTED if i < 6 else AMBER)
    s.text(CM, 5.85, W - 2 * CM, 1.25, [
        dict(text="Each sheet shows top, front and right views plus an isometric in the part-local frame, with dimensions, hole patterns, instance count, volume and mass bound, and a title block stating that the geometry is not released.", after=5),
        dict(text="Pitch and offset labels were confirmed against model coordinates; the 282 automated checks compare STL bounding boxes, volumes and sliced features to the model, and are not an independent dimensional proof.", color=MUTED, after=5),
        dict(text="Print orientations in PDR/supporting/mechanical/part_family_table.md are proposals only and have not been checked in a slicer.", color=MUTED)], size=9.5)

    # --- findings
    s = std(deck, "03  Mechanical detail: printed parts", "Interface findings from the drawing and overlay checks", "est",
            "Sources: drawing_verification.md, part_family_table.md, blender_vs_freecad_B.md. All hardware-dependent values are PLACEHOLDER or CANDIDATE.")
    mark(deck, s, "mechfind")
    earlier(s)
    rows = [["#", "Finding", "Why it matters", "Action"],
            ["1", "Cassette bolt line (\u00b19.5 mm) lies inside the candidate \u00d819.9 mm motor footprint", "One end of each cassette bolt sits under the motor: access order unclear", "Confirm with real motor; bolts from below or motor off first"],
            ["2", "Four \u00d82.2 M2 holes on the 9 \u00d7 9 pattern reach radius 7.46 mm, beyond the 7 mm seat boss", "Boss edge is notched by 0.464 mm", "Enlarge boss or shift pattern after measuring the motor"],
            ["3", "Hatch-to-prop plan clearance is 3.75 mm", "Passes a 3 mm check by only 0.75 mm and depends on the candidate 76.5 mm prop", "Re-check with the real prop; revise hatch (slide {#geometry})"],
            ["4", "Arms, cassettes and skids are single bodies placed by rotation or translation", "Interchangeable and not handed: one spare part per type", "Keep one printed spare of each"],
            ["5", "Tray (B-07) and strut (B-08) exist only in the Blender model", "No hole or fastener data; not in the parametric master", "Decide the battery layout before drawing them"],
            ["6", "Renders and the CG estimate describe the Blender layout", "Do not mix their numbers with these drawings (R-14)", "Rebuild renders and CG from the chosen master"]]
    s.table(CM, 1.3, [0.4, 4.6, 4.1, 3.23], rows, size=9.3, pad=0.06, maxh=5.6)
    return deck


def build_drawings_appendix(deck):
    for i, sh in enumerate(SHEETS, 1):
        s = deck.slide()
        s.notes = f"{sh['part_id']} {sh['title']}: {sh['confidence']}. Full A3 sheet in PP_Drone_B_Part_Drawings.pdf."
        s.image(os.path.join(ROOT, sh["png"]), 0, 0, W, H, fit="contain")
        mark(deck, s, "dwg_" + sh["part_id"].replace("-", ""))
        s.text(W - 3.4, 7.27, 3.3, 0.15, f"Appendix B{i}  |  earlier FreeCAD master  |  slide {len(deck.slides)}", size=7, color=MUTED, align="r")
    return deck
