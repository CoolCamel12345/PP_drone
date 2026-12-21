"""Build PDR/PP_Drone_PDR_BOM.xlsx from bom_data.py + calc outputs. Run with the venv python."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import bom_data as B

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "PP_Drone_PDR_BOM.xlsx")

HDR = PatternFill("solid", fgColor="14171C"); HF = Font(name="Arial", bold=True, color="3FD0E0", size=10)
BODY = Font(name="Arial", size=10); BOLD = Font(name="Arial", size=10, bold=True)
AMB = PatternFill("solid", fgColor="FFF3D6"); GRN = PatternFill("solid", fgColor="DDF3E8"); RED = PatternFill("solid", fgColor="F8DAD8")
thin = Side(style="thin", color="C9CED6"); BRD = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
STAT = {"SELECTED": GRN, "PROPOSED": AMB, "UNRESOLVED": RED}

wb = Workbook()


def header(ws, row, cols):
    for i, c in enumerate(cols, 1):
        x = ws.cell(row=row, column=i, value=c); x.fill = HDR; x.font = HF; x.alignment = Alignment(wrap_text=True, vertical="center"); x.border = BRD


def widths(ws, ws_w):
    for i, w in enumerate(ws_w, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


# ---------------------------------------------------------------- README
ws = wb.active; ws.title = "README"
rows = [
    ("PP Drone: Preliminary Design Review BOM and budget", True),
    ("Prepared 2026-12-20. Educational, unbuilt prototype. Preliminary; NOT a purchase authorisation. No parts have been purchased.", False),
    ("", False),
    ("Sheets", True),
    ("BOM: every major component by subsystem (component, manufacturer, model, qty, unit cost, extended cost, specs, rationale, interface, status).", False),
    ("Budget: expected cost build-up with formulas, three scenarios against the $300 target. Edit blue cells to test scenarios.", False),
    ("Shipping: per-vendor shipping assumptions and which are published vs estimated.", False),
    ("Procurement: what is bought, selected, still to source.", False),
    ("Mass: all-up mass budget (published masses plus labelled assumptions).", False),
    ("Printed parts: Concept B part list with 100%-infill upper-bound mass and manufacturing readiness.", False),
    ("Open specs: hardware data that is NOT verified and blocks procurement or CAD freeze.", False),
    ("Sources: dated source register.", False),
    ("", False),
    ("Status vocabulary", True),
    ("SELECTED = baseline choice in BOM.md. PROPOSED = candidate pending verification. UNRESOLVED = no part chosen or data missing.", False),
    ("Price basis: D = price displayed by retailer on 2026-12-20 (volatile; re-check before ordering). E = estimate / allowance. U = user-supplied or assumed owned (cash $0).", False),
    ("Nothing in this workbook claims a component is compatible, airworthy or approved. Exact motor + prop + battery performance is unverified.", False),
]
for i, (t, b) in enumerate(rows, 1):
    c = ws.cell(row=i, column=1, value=t); c.font = Font(name="Arial", bold=b, size=12 if i == 1 else 10); c.alignment = Alignment(wrap_text=True)
ws.column_dimensions["A"].width = 140

# ---------------------------------------------------------------- BOM
ws = wb.create_sheet("BOM")
cols = ["Subsystem", "Component", "Manufacturer", "Model", "Qty", "Unit cost [USD]", "Extended cost [USD]", "Price basis", "In expected budget",
        "Specifications", "Selection rationale", "Interface", "Status", "Source refs"]
header(ws, 1, cols)
r = 2
for row in B.BOM:
    sub, comp, mfr, model, qty, unit, basis, specs, why, iface, status, src, inb = row
    vals = [sub, comp, mfr, model, qty, unit, f"=E{r}*F{r}", basis, "yes" if inb else "no", specs, why, iface, status, src]
    for ci, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=ci, value=v); c.font = BODY; c.alignment = WRAP; c.border = BRD
    ws.cell(row=r, column=6).number_format = '$#,##0.00'; ws.cell(row=r, column=7).number_format = '$#,##0.00'
    ws.cell(row=r, column=6).font = Font(name="Arial", size=10, color="0000FF")
    ws.cell(row=r, column=13).fill = STAT[status]
    r += 1
ws.cell(row=r + 1, column=6, value="Total (rows marked 'yes')").font = BOLD
ws.cell(row=r + 1, column=7, value=f'=SUMIF(I2:I{r-1},"yes",G2:G{r-1})').number_format = '$#,##0.00'
ws.cell(row=r + 1, column=7).font = BOLD
widths(ws, [12, 30, 14, 30, 6, 11, 12, 8, 9, 60, 48, 40, 12, 24])
ws.freeze_panes = "C2"
bom_last = r - 1

# ---------------------------------------------------------------- Budget
ws = wb.create_sheet("Budget")
header(ws, 1, ["Line", "Amount [USD]", "Basis / note"])
bd = B.budget()
lines = [
    ("Core flight + ground hardware (motors, props, AIO, battery, charger, radio, cells)", f'=SUMIFS(BOM!G2:G{bom_last},BOM!I2:I{bom_last},"yes",BOM!A2:A{bom_last},"Propulsion")+SUMIFS(BOM!G2:G{bom_last},BOM!I2:I{bom_last},"yes",BOM!A2:A{bom_last},"Avionics")+SUMIFS(BOM!G2:G{bom_last},BOM!I2:I{bom_last},"yes",BOM!A2:A{bom_last},"Power")+SUMIFS(BOM!G2:G{bom_last},BOM!I2:I{bom_last},"yes",BOM!A2:A{bom_last},"Radio")', "Displayed retailer prices 2026-12-20; matches BOM.md $255.88 minus its $15 hardware allowance"),
    ("Hardware, safety and consumables (must-have list replacing the $15 allowance)", f'=SUMIFS(BOM!G2:G{bom_last},BOM!I2:I{bom_last},"yes")-B2', "M3 kit, nylon nuts, insert allowance (estimate), strap, LiPo bag"),
    ("Subtotal before shipping and tax", "=B2+B3", ""),
    ("Shipping (sum of Shipping sheet)", "=SUM(Shipping!D2:D6)", "Only BETAFPV is a published rate; others are estimates"),
    ("EXPECTED TOTAL (before tax)", "=B4+B5", "Compare with the $300 target"),
    ("Contingency", "=B4*B10", "Rate in B10"),
    ("PLANNING TOTAL (with contingency, before tax)", "=B6+B7", "Tax not estimated"),
    ("", None, ""),
    ("Target budget (CST-001)", B.TARGET_USD, "Project-lead target, includes shipping and tax"),
    ("Contingency rate", B.CONTINGENCY, "Assumption"),
    ("", None, ""),
    ("Expected total minus target", "=B6-B9", "Positive means over target"),
    ("Planning total minus target", "=B8-B9", ""),
    ("", None, ""),
    ("SCENARIOS", None, ""),
    ("Low: BOM.md as written ($255.88) + published AIO shipping $5, all else consolidated/free", bd["low"], "Optimistic; requires hardware allowance to hold at $15 and free shipping elsewhere"),
    ("Expected: itemised must-haves + estimated shipping", "=B6", "Base case"),
    ("High: expected + contingency", "=B8", "Before sales tax"),
    ("", None, ""),
    ("Sensitivity: if radio + cells already owned", "=B6-(BOM!G7+BOM!G8)", "Rows 7-8 of BOM sheet; ownership not recorded"),
    ("Sensitivity: motor price reverts to list $15.99", "=B6+4*(15.99-14.07)", "Retailer showed a 'price drop' from $15.99 to $14.07"),
]
for i, (a, b, n) in enumerate(lines, 2):
    ws.cell(row=i, column=1, value=a).font = BOLD if a.isupper() or "TOTAL" in a else BODY
    c = ws.cell(row=i, column=2, value=b); c.font = BODY
    c.number_format = '0%' if "rate" in a else '$#,##0.00'
    ws.cell(row=i, column=3, value=n).font = BODY
    for ci in (1, 3): ws.cell(row=i, column=ci).alignment = WRAP
ws["B10"].font = Font(name="Arial", size=10, color="0000FF"); ws["B9"].font = Font(name="Arial", size=10, color="0000FF")
for a in ("A6", "B6", "A8", "B8"): ws[a].font = BOLD
widths(ws, [78, 16, 78])

# ---------------------------------------------------------------- Shipping
ws = wb.create_sheet("Shipping")
header(ws, 1, ["Vendor", "Items", "Order subtotal [USD]", "Shipping [USD]", "Basis"])
for i, (v, it, sub, sh, bs) in enumerate(B.SHIPPING, 2):
    for ci, x in enumerate([v, it, round(sub, 2), sh, bs], 1):
        c = ws.cell(row=i, column=ci, value=x); c.font = BODY; c.alignment = WRAP
    ws.cell(row=i, column=3).number_format = '$#,##0.00'; ws.cell(row=i, column=4).number_format = '$#,##0.00'
    ws.cell(row=i, column=4).font = Font(name="Arial", size=10, color="0000FF")
ws.cell(row=8, column=1, value="Tax is not estimated (jurisdiction unknown). Most vendors' free-shipping thresholds ($100-$199) are not reached by one order.").font = BODY
widths(ws, [18, 40, 18, 14, 80])

# ---------------------------------------------------------------- Procurement
ws = wb.create_sheet("Procurement")
header(ws, 1, ["Item", "Subsystem", "Status", "Purchased", "Blocking question before ordering"])
blocks = {
    "Brushless motor": "Prop retention on 1.5 mm shaft; exact 3S + 3016 thrust/current unknown. Recommend buy 4 + test one pair first.",
    "Propeller 4-pack (2 CW + 2 CCW)": "Retention method unpublished; hub 5.5 mm vs 4 mm shaft protrusion.",
    "AIO flight controller + 4-in-1 ESC + ELRS receiver": "Only the ICM42605/F405 variant is in stock; outline, mounting-hole diameter and motor-pad labels not published.",
    "Flight battery": "Balance plug type not stated; measure delivered pack. 80C is a label.",
    "Balance charger": "US plug version and US price unidentified.",
    "Transmitter (ELRS, FCC)": "Order the ELRS variant (headline price is the non-ELRS model).",
    "Transmitter cells (2-pack 18650)": "Cannot ship without a radio; same order.",
}
for i, row in enumerate(B.BOM, 2):
    vals = [row[1], row[0], row[10], "no (nothing purchased)", blocks.get(row[1], "")]
    for ci, v in enumerate(vals, 1):
        c = ws.cell(row=i, column=ci, value=v); c.font = BODY; c.alignment = WRAP; c.border = BRD
    ws.cell(row=i, column=3).fill = STAT[row[10]]
widths(ws, [46, 14, 12, 22, 90])

# ---------------------------------------------------------------- Mass
ws = wb.create_sheet("Mass")
calc = json.load(open(os.path.join(ROOT, "supporting", "calculations", "propulsion_screening.json")))
header(ws, 1, ["Item", "Low [g]", "High [g]", "Basis"])
mass = [
    ("Motors x4", 36.4, 36.4, "iFlight 9.1 g each with leads (manufacturer claim)"),
    ("AIO board", 5.58, 5.92, "BETAFPV 5.58 g / 5.92 g with motor connectors"),
    ("Propellers x4", 4.72, 4.96, "1.18 g / 1.24 g each"),
    ("Battery", 60, 64, "RDQ 62 g +/-2 g"),
    ("Printed frame (25-60% effective infill of the 75.1 g solid bound)", round(0.25 * calc["frame_mass_100pct_g"], 1), round(0.60 * calc["frame_mass_100pct_g"], 1), "ASSUMPTION; slicer value TBD"),
    ("Fasteners + inserts", 6, 10, "ASSUMPTION"),
    ("Wiring, cord, capacitor, straps", 6, 12, "ASSUMPTION"),
]
for i, row in enumerate(mass, 2):
    for ci, v in enumerate(row, 1):
        c = ws.cell(row=i, column=ci, value=v); c.font = BODY; c.alignment = WRAP
n = len(mass) + 1
ws.cell(row=n + 1, column=1, value="TOTAL").font = BOLD
ws.cell(row=n + 1, column=2, value=f"=SUM(B2:B{n})").font = BOLD; ws.cell(row=n + 1, column=3, value=f"=SUM(C2:C{n})").font = BOLD
ws.cell(row=n + 2, column=1, value="Simulation assumed mass [g]"); ws.cell(row=n + 2, column=2, value=350); ws.cell(row=n + 2, column=4, value="default_config.m; assumption, 2.0-2.5x this budget (risk R-02)")
widths(ws, [62, 10, 10, 70])

# ---------------------------------------------------------------- Printed parts
ws = wb.create_sheet("Printed parts")
mj = json.load(open(os.path.join(ROOT, "..", "Mechanical", "comparison", "metrics_concept_B.json")))
header(ws, 1, ["Part (Blender name)", "Material / process", "100%-infill mass [g]", "Proposed orientation (not validated)", "Readiness"])
orient = {"plate": "flat on bed; layers parallel to plate", "arm": "flat on bed; thrust bending loads layer interfaces, evaluate edge-on or stiffer filament", "cassette": "flat, motor face up",
          "hatch": "flat, top face down", "tray": "flat", "skid": "flat", "strut": "flat"}
for i, p in enumerate([p for p in mj["parts"] if p["kind"] == "printed"], 2):
    nm = p["name"]
    key = next((k for k in orient if k in nm), "plate")
    vals = [nm, "PLA (initial), Prusa FDM", p["mass_100pct_g"], orient[key], "Concept geometry. Needs real hardware dims, tolerance and fastener design before release. Fit-check print only."]
    for ci, v in enumerate(vals, 1):
        c = ws.cell(row=i, column=ci, value=v); c.font = BODY; c.alignment = WRAP; c.border = BRD
widths(ws, [28, 24, 14, 60, 70])

# ---------------------------------------------------------------- Open specs
ws = wb.create_sheet("Open specs")
header(ws, 1, ["Item", "Missing / unverified data", "Why it matters", "How to close"])
open_items = [
    ("Motor + prop + 3S", "Thrust, current, RPM, temperature for XING2 1404 3000KV with Gemfan 3016 on 3S (none published; only '4030' @ 16 V)", "PERF-006 thrust/current margin, gains, flight time", "Bench static-thrust test of one motor/prop on a measured 3S pack (restrained, supervised)"),
    ("Prop retention", "How a 1.5 mm bore, 5.5 mm hub prop is retained on a 1.5 mm shaft with 4 mm protrusion", "Prop loss in flight; CAD clearance", "Inspect delivered parts; consult maker documentation"),
    ("AIO outline", "PCB outline and height, mounting hole diameter, keep-outs, motor pad labels and numbering", "FC mount, hatch fit, wiring paths", "Measure delivered board with calipers; controlled drawing if obtainable"),
    ("AIO input voltage", "Numeric maximum voltage ('2-3S' only)", "12.6 V fully charged margin", "Maker confirmation / manual"),
    ("Battery", "Balance plug type, actual dimensions, continuous current", "Charger compatibility, tray fit", "Inspect delivered pack"),
    ("Charger", "US plug/price; balance connector compatibility", "Procurement", "Identify US-supplied SKU"),
    ("Mass properties", "CG, inertia of the real build", "Simulation parameters, MECH-006", "Weigh parts; CG test; bifilar swing later"),
    ("Print strength", "PLA joint, arm and cassette strength; vibration", "MECH-005", "Test coupons; load/impact tests; structural analysis"),
]
for i, row in enumerate(open_items, 2):
    for ci, v in enumerate(row, 1):
        c = ws.cell(row=i, column=ci, value=v); c.font = BODY; c.alignment = WRAP; c.border = BRD
widths(ws, [22, 70, 44, 60])

# ---------------------------------------------------------------- Sources
ws = wb.create_sheet("Sources")
src = open(os.path.join(ROOT, "supporting", "sources", "source_register.md")).read().splitlines()
ws.cell(row=1, column=1, value="Source register (copied from PDR/supporting/sources/source_register.md, all accessed 2026-12-20)").font = BOLD
for i, line in enumerate(src, 3):
    ws.cell(row=i, column=1, value=line).font = BODY
ws.column_dimensions["A"].width = 160

wb.save(OUT)
print("saved", OUT)
