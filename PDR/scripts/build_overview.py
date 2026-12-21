"""PDR Overview: bite-size, five-minute summary regenerated after each design iteration.
Run: python build_overview.py   ->  PDR/PP_Drone_PDR_Overview.pdf / .pptx
Edit ITERATION and the content below at each iteration. Numbers come from the CAD docs where possible."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit import Deck
from deck_common import *

ITER = "Iteration 3: lightweight airframe, structural fixes, motor-fit update"
DATE = "2026-12-21"
CR = os.path.join(MECH, "Concept_B_CAD_LW", "renders")
INS = json.load(open(os.path.join(MECH, "Concept_B_CAD_LW", "docs", "inspection.json")))
bom = open(os.path.join(MECH, "Concept_B_CAD_LW", "docs", "BOM_ConceptB_CAD.md")).read()
PRINTED = sum(float(m.group(1)) for m in re.finditer(r"\| printed \|[^|]*\|[^|]*\|\s*([\d.]+)\s*\|", bom))
TOTAL = INS["mass_cg"]["total_g_excluding_fasteners_wires"]
PERF = json.load(open(os.path.join(ROOT, "data", "performance_estimates_2026-12-21.json")))
B = [r for r in PERF if r["mass_case"].startswith("B")]

d = Deck()


def slide(title, basis=None):
    s = std(d, "PDR overview  |  " + DATE, title, basis)
    return s


def foot(s):
    pass


# 1 title ---------------------------------------------------------------------
s = d.slide()
s.image(os.path.join(CR, "ConceptB_CAD_01_hero_assembled.png"), 5.6, 0, W - 5.6, H, fit="cover", crop=(0, 34, 1920, 1080), align="r")
s.rect(0, 0, 6.0, H, fill=BG)
s.text(0.6, 0.6, 5.2, 0.25, "PDR OVERVIEW  |  5-MINUTE READ", size=11, color=CYAN, bold=True)
s.text(0.6, 1.5, 5.2, 1.2, "PP DRONE", size=50, color=WHITE, bold=True)
s.text(0.6, 2.6, 5.1, 1.2, ITER, size=15, color=TXT)
s.line(0.6, 3.85, 2.6, 3.85, CYAN, 2)
s.text(0.6, 4.05, 5.1, 1.2, [dict(text=DATE, after=4), dict(text="Full detail: PP_Drone_PDR.pdf", color=MUTED)], size=11.5, color=TXT)
x = 0.6
for lab, col in (("EDUCATIONAL PROTOTYPE", CYAN), ("NOT AIRWORTHY", AMBER)):
    x += s.chip(x, 6.55, lab, col) + 0.1
s.text(0.6, 6.95, 5.2, 0.3, "Unbuilt. All performance numbers are estimates.", size=8, color=MUTED)

# 2 where we are --------------------------------------------------------------
s = slide("Where we are: designed, simulated, not yet bought or built", "mix")
cols = [("DONE", GREEN, ["Full CAD (FreeCAD + STEP for SolidWorks)", "Lightweight frame, 8 printed part types", "Control sim, stable on estimated mass", "Structural screening, thrust-stand design", "Hardware runbook (what to do when parts arrive)"]),
        ("NOT DONE", AMBER, ["No parts ordered or printed", "No measured thrust, mass or fit", "No FEA beyond screening (SolidWorks later)", "Cable-path test not re-run for this frame", "No flight approval requested"]),
        ("NEXT", CYAN, ["Order parts (list on slide 9)", "Caliper motor, prop, AIO on arrival", "Print fit-check set, then final set", "Thrust-stand test of one motor", "Update sim, tune, then gated flight"])]
x = CM
for t, c, items in cols:
    panel(s, x, 1.4, 4.0, 5.3, t, tcolor=c)
    bullets(s, x + 0.15, 1.8, 3.7, 4.8, items, size=13, after=10)
    x += 4.16

# 3 aircraft at a glance ------------------------------------------------------
s = slide("The aircraft at a glance", "mix")
s.image(os.path.join(CR, "ConceptB_CAD_03_iso_assembled.png"), CM, 1.3, 7.4, 5.6, fit="contain")
env = INS["envelope"]
rows = [["Class", "3-inch quad, 3S, open props"],
        ["Frame", "Modular PLA, 4 arms, honeycomb plates"],
        ["Span (envelope)", f"{env['x'][1]-env['x'][0]:.0f} mm"],
        ["Printed mass", f"{PRINTED:.1f} g (100% infill bound)"],
        ["Model total", f"{TOTAL:.0f} g (published masses)"],
        ["Expected AUW", "about 140-200 g (estimate)"],
        ["Target cost", "$300 (about $23 over, accepted)"],
        ["Fasteners", "Aluminium M3; off-the-shelf nylon"]]
s.table(8.1, 1.4, [1.7, 3.05], rows, size=10.5, pad=0.07, maxh=5)

# 4 what changed --------------------------------------------------------------
s = slide("What changed this iteration", "mix")
rows = [["Change", "Why", "Effect"],
        ["Lightweight frame (no skids, I-arms, honeycomb plates, tray)", "Better thrust-to-weight", "Printed 109.7 to 81.4 g"],
        ["Strut leg 7x10 mm, wider flange; print on its side", "Screening showed a weak landing leg", "About 2.5x margin; +4.6 g"],
        ["Bottom-plate border 1.6 mm; arm groove and channel moved", "Thin ribs and a 0.63 mm wall", "Wall about 1.4 mm; peak stress down"],
        ["Motor mount: 9 mm bolt circle, shorter body, M2x7", "Datasheet showed a circle, not a square", "Cassette slots fit both; caliper to confirm"],
        ["Fasteners: aluminium, nylon off the shelf", "Mass and cost", "About 14 g vs 43 g steel"]]
s.table(CM, 1.4, [5.6, 3.7, 3.03], rows, size=11, pad=0.09, maxh=4.5)
s.text(CM, 6.2, W - 2 * CM, 0.7, "Zero solid-to-solid interference in CAD. This is not proof of fit; real parts will differ.", size=12, color=AMBER)

# 5 performance ---------------------------------------------------------------
s = slide("Estimated performance (upper bounds, unvalidated)", "est")
a, b = B[0], B[1]
big = [("T/W", f"{a['TW']} to {b['TW']}", "hover needs 1.0"),
       ("Climb", f"{a['climb_acc_g']} to {b['climb_acc_g']} g", "vertical accel"),
       ("Sprint", f"{a['horiz_acc_g']} to {b['horiz_acc_g']} g", "horizontal accel"),
       ("Top speed", f"{a['vmax_mps']['high 0.030']:.0f} to {b['vmax_mps']['low 0.010']:.0f} m/s", "about 40-100 km/h")]
x = CM
for t, v, sub in big:
    panel(s, x, 1.5, 2.95, 2.4, t, tcolor=CYAN)
    s.text(x + 0.15, 2.0, 2.7, 0.8, v, size=24, color=WHITE, bold=True)
    s.text(x + 0.15, 3.1, 2.7, 0.5, sub, size=11, color=MUTED)
    x += 3.13
bullets(s, CM, 4.3, W - 2 * CM, 2.5, [
    "Case: about 162 g, two thrust estimates that disagree by 1.8x, so the range is wide.",
    "Top speed depends on drag area, which is a guess. Real number will be lower.",
    "Only a thrust-stand test on the real motor and prop settles this."], size=13, after=8)

# 6 structure -----------------------------------------------------------------
s = slide("Strength: screening only, SolidWorks FEA to follow", "est")
rows = [["Part", "Case", "Margin (safety factor 2 applied)"],
        ["Arm", "Hover / max thrust / 10 g bump", "18 / 13 / 6"],
        ["Strut (as first drawn)", "5 g two-leg landing", "0.96, so redesigned (v3 on its side: about 2.4+)"],
        ["Bottom plate", "3 / 5 / 10 g", "1.8 / 1.06 / 0.23 before thicker border"],
        ["Top plate and tray", "5 g", "2.6 and 3.9 or more"]]
s.table(CM, 1.4, [3.2, 4.4, 4.73], rows, size=12, pad=0.1, maxh=3.5)
bullets(s, CM, 4.3, W - 2 * CM, 2.5, [
    "Weak spots: single-leg hard landing, and thin ribs in the bottom plate.",
    "Arm first bending mode (about 290-370 Hz) sits near prop frequency. Watch for resonance on the bench.",
    "PLA creeps and softens near warm motors. Keep it off the motor bells."], size=13, after=8)

# 7 risks ---------------------------------------------------------------------
s = slide("Top risks", "mix")
rows = [["Risk", "Why it matters", "Closed by"],
        ["Motor and prop fit (R-03)", "Hole pattern, hub holes unconfirmed", "Calipers on arrival"],
        ["Thrust margin (R-04, R-19)", "T/W estimate is low confidence", "Thrust stand"],
        ["Sim vs real build (R-02)", "Mass and inertia were off", "Update list in reports/"],
        ["PLA joints (R-01, R-20)", "Thin ribs, creep, crash loads", "Fit-check prints, FEA, spares"],
        ["LiPo handling (R-06)", "Fire risk, no fuse chosen", "Bag, supervised charging"]]
s.table(CM, 1.4, [3.6, 5.0, 3.73], rows, size=12, pad=0.1, maxh=4.0)
s.text(CM, 5.7, W - 2 * CM, 0.8, "Full register: 21 risks in the PDR. Nothing here is approved or flight-ready.", size=12, color=MUTED)

# 8 order of operations -------------------------------------------------------
s = slide("When the hardware arrives", "prop")
steps = [("P0", "Inspect and measure"), ("P1", "Fit-check prints"), ("P2", "Final prints, assemble"), ("P3", "Bench, props off"),
         ("P4", "Thrust stand"), ("P5", "Update sim, tune"), ("P6", "Restrained tests"), ("P7", "Free hover")]
x = CM; y = 1.6
for i, (k, t) in enumerate(steps):
    xx = CM + (i % 4) * 3.1; yy = 1.6 + (i // 4) * 2.1
    panel(s, xx, yy, 2.95, 1.8, k, tcolor=CYAN)
    s.text(xx + 0.15, yy + 0.5, 2.65, 1.0, t, size=15, color=WHITE, bold=True)
s.text(CM, 5.9, W - 2 * CM, 0.9, "Every phase ends at a gate you sign off. First flight uses vendor firmware (SW-002). Details: PDR section 10.", size=13, color=AMBER)

# 9 before ordering -----------------------------------------------------------
s = slide("Before ordering and printing: what is still open", "mix")
panel(s, CM, 1.4, 6.1, 5.3, "Safe to order now", tcolor=GREEN)
bullets(s, CM + 0.15, 1.8, 5.8, 4.8, ["Motor, props, AIO flight controller, receiver, battery, charger, LiPo bag", "Aluminium M3 and M2 screws plus nylon spares, extra M2x5/M2x7", "PLA, 0.01 g scale, calipers, 2.5 mm hex key", "Spare props (lots)"], size=13, after=10)
panel(s, CM + 6.23, 1.4, 6.1, 5.3, "Wait or decide first", tcolor=AMBER)
bullets(s, CM + 6.38, 1.8, 5.8, 4.8, ["Print cassettes (CB05) only after caliper check of the motor", "Print one arm and one strut first as test pieces", "Fuse and LiPo charging plan (R-06)", "Thrust stand: decide ESC route and abort limits when parts arrive", "Prices are not live: Amazon was unreachable, check carts"], size=13, after=10)

d.save_pptx(os.path.join(PDR, "PP_Drone_PDR_Overview.pptx"), title="PP Drone - PDR Overview", author="PP Drone project")
d.save_pdf(os.path.join(PDR, "PP_Drone_PDR_Overview.pdf"))
print("overview slides", len(d.slides), "printed", PRINTED, "total", TOTAL)
