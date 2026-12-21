"""Figures 12_modularity.png and 13_layout_comparison.png (1920x1080 dark, same style as PDR/figures/diagrams/*).
All numbers are read from part_family_table.json (derived from the FreeCAD dump) or from the cited Blender-side files."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dlib import *

ROOT = "/Users/warrenschindler/Documents/PP_drone/PP_drone"
OUT = f"{ROOT}/PDR/figures/diagrams"
PF = json.load(open(f"{ROOT}/PDR/supporting/mechanical/part_family_table.json"))
S = PF["summary"]; PARTS = {p["part"]: p for p in PF["parts"]}
R = S["replacement_fastener_counts"]; F = S["fastener_sites_from_holes"]


def title(ax, t, sub):
    ax.text(4, 4.6, t, color=TXT, fontsize=24, fontweight="bold", va="center")
    ax.text(4, 8.6, sub, color=MUTED, fontsize=12.5, va="center")


def modularity():
    fig, ax = canvas()
    title(ax, "Concept B modularity: 3 module types, 6 unique printed parts, 13 instances",
          "FreeCAD master. Counts come from the model's hole features and App::Link placements (concept geometry, not released).")
    box(ax, 62, 11, 36, 9.5, "Concept B airframe", "PLA, FreeCAD master", align="center", fs=14, sfs=11, ec=CYAN)
    # containers
    container(ax, 4, 29, 50, 35.5, "CHASSIS MODULE (1x)")
    container(ax, 58, 29, 56, 35.5, "ARM MODULE (4x identical)")
    container(ax, 118, 29, 38, 35.5, "SKID MODULE (2x identical)")
    for x in (45, 105, 150):
        arrow(ax, [(80, 20.5), (80, 24.5), (x, 24.5), (x, 29)], GREY, 1.6, head=True)
    def part(x, y, w, p, extra=""):
        q = PARTS[p]
        box(ax, x, y, w, 9.6, f"{q['id']}  {p}", f"qty {q['qty']}   {q['mass_bound_g_each']:.2f} g each (bound)\n{' x '.join(f'{v:.2f}'.rstrip('0').rstrip('.') for v in q['bbox_mm'])} mm",
            ec=CYAN, fc=PANEL, fs=12.5, sfs=10.5, tag=extra or None, tagc=GREEN)
    part(7, 33, 44, "BottomPlate"); part(7, 43.5, 44, "TopPlate"); part(7, 53.5, 44, "Hatch")
    part(61, 33, 24, "Arm", "x4")
    part(88, 33, 24, "MotorCassette", "x4")
    box(ax, 61, 47, 51, 10, "Motor + propeller (hardware, NOT printed)", "XING2 1404 + Gemfan 3016: PLACEHOLDER / CANDIDATE", ec=AMBER, ls="--", fc=PANEL2, fs=11.5, sfs=10.5, tag="x4", tagc=GREEN)
    arrow(ax, [(85, 37.8), (88, 37.8)], GREEN, 2.0, head=False)
    ax.text(86.5, 44.6, f"{F['cassette_to_arm_bolts_per_cassette']} x M3", color=GREEN, fontsize=10.5, ha="center", va="center", bbox=dict(fc=BG, ec="none", pad=1))
    arrow(ax, [(100, 42.6), (100, 47)], GREEN, 2.0, head=False)
    ax.text(103.5, 45, f"{F['motor_m2_screws_per_motor']} x M2", color=GREEN, fontsize=10.5, ha="left", va="center", bbox=dict(fc=BG, ec="none", pad=1))
    part(121, 33, 32, "Skid", "x2")
    ax.text(137, 47, f"{F['skid_bolts_per_skid']} bolts each\nto bottom plate", color=GREEN, fontsize=11, ha="center", va="center", linespacing=1.4)
    # interface labels between modules
    ax.text(86, 61, "4 App::Link placements: rotation only (yaw 45, 135, 225, 315 deg), no mirror", color=MUTED, fontsize=10.2, ha="center", va="center")
    ax.text(56, 66.8, f"arm module to chassis: {F['arm_clamp_bolts_per_arm']} clamp bolts per arm (through top plate, post, arm, bottom plate)", color=GREEN, fontsize=11, ha="left", va="center")
    ax.text(4, 66.8, f"hatch to top plate: {F['hatch_bolts']} bolts", color=GREEN, fontsize=11, ha="left", va="center")
    # KPI cards
    cw = 48
    def card(x, head, big, sub, c):
        ax.add_patch(FancyBboxPatch((x, 70), cw, 17, boxstyle="round,pad=0,rounding_size=1.2", fc=PANEL, ec=LINE, lw=1.4, zorder=2))
        ax.text(x + 2.2, 72.4, head, color=MUTED, fontsize=12, va="center", zorder=3)
        ax.text(x + 2.2, 77.4, big, color=c, fontsize=26, fontweight="bold", va="center", zorder=3)
        ax.text(x + 2.2, 83.0, sub, color=MUTED, fontsize=10.5, va="center", zorder=3, linespacing=1.4)
    card(4, "REPLACE ONE ARM MODULE (arm + cassette + motor)", f"{R['arm_module_arm_plus_cassette_plus_motor']} fasteners",
         f"{R['arm_module_arm_plus_cassette_plus_motor']} clamp bolts. Printed arm only: {R['arm_printed_part_only']}.  Cassette only: {R['cassette_printed_part_only']} ({F['cassette_to_arm_bolts_per_cassette']} M3 + {F['motor_m2_screws_per_motor']} M2).\nHole counts only; thread, nut / insert and length not specified.", GREEN)
    card(56, "PART COMMONALITY", f"{S['master_unique_printed_parts']} unique / {S['master_printed_instances']} instances",
         f"{S['instances_from_repeated_designs']} of {S['master_printed_instances']} instances come from 3 repeated designs\n(Arm x4, MotorCassette x4, Skid x2): {S['commonality_instances_per_unique']} instances per unique part.", CYAN)
    card(108, "PRINTED MASS, ALL INSTANCES", f"{S['printed_mass_bound_total_g']:.1f} g (upper bound)",
         "PLA 1.24 g/cm3 on BRep volume, 100 % infill.\nNot slicer output; excludes hardware and fasteners.", AMBER)
    legend(ax, [(CYAN, "-", "printed part (master CAD)"), (AMBER, "--", "hardware, not printed"), (GREEN, "-", "fastener / instance count")], y=88.9)
    save(fig, f"{OUT}/12_modularity.png")


ROWS = [
    ("Printed solids", "18: 2 plates, 4 arms, 4 cassettes, hatch,\ntray, 2 skid rails, 4 skid struts", "13 instances, 6 unique: 2 plates, hatch,\n4 arms, 4 cassettes, 2 skids", "DIFFERS", AMBER),
    ("Plates", "68 x 48 x 3 each (STL bbox); 6 mm gap\nbetween them is the arm clamp gap", "64 x 64 x 3 (+4 rails = 7; +3 FC posts = 6);\n21 mm bay between plates (battery_H + 1)", "DIFFERS", AMBER),
    ("Arm mounting", "6 mm arm sandwiched between plates;\n6 separate standoffs (hardware)", "arm sits on bottom plate with 2 integral\n7 x 21 mm clamp posts; no standoffs", "DIFFERS", AMBER),
    ("Battery", "underslung strapped tray under bottom plate:\n72 x 35 x 24 mm (z -26 to -2)", "between the plates on 2 rails (56 x 2 x 4);\nno tray or strap (2 strap slots in each plate)", "DIFFERS", AMBER),
    ("FC cover (hatch)", "38 x 38 x 12.5 on top plate; 4 corner\nscrews at (+/-15.5, +/-15.5)", "36 x 58 x 12.6 incl. lugs; 2 lug bolts at\n(0, +/-24); FC on 4 posts 3 mm high", "DIFFERS", AMBER),
    ("Skids", "2 rails 80 x 6 x 6 + 4 struts\n(8 x 13.8 x 31 each, 4 strut screws)", "2 bolt-on skids 96 x 8 x 22 with integral\nuprights, 4 bolts total; no struts", "DIFFERS", AMBER),
    ("Fasteners modelled", "24 screws: 8 clamp, 8 cassette,\n4 hatch, 4 strut", "none modelled; clearance holes only:\n22 at 3.4 mm, 20 at 2.2 mm", "DIFFERS", AMBER),
    ("Envelope X x Y x Z (mm)", "170 x 170 x 70.9 swept-disc (dim_meta);\nmetrics span 152.9 x 162.1 x 70.9", "169.9 x 169.9 x 61.6; top is the hatch\n(z = 26.1), props at z 20.4 to 21.4", "DIFFERS", AMBER),
    ("Props, motor spacing", "placeholder blade mesh, swept dia 76.66;\nmotors at +/-46.67; prop gap 16.84", "flat disc dia 76.5 x 1 mm; motors at +/-46.7;\nprop gap 16.9", "~SAME", GREEN),
    ("Structure to prop clearance", "17.5 mm (printed structure to blade plane)", "3.75 mm plan clearance, hatch to prop disc", "NOT\nCOMPARABLE", GREY),
    ("Printed mass bound", "75.1 g (18 solids, 100 % infill)", "77.2 g (13 instances, 100 % infill)", "~SAME", GREEN),
    ("Part commonality", "arms, cassettes: congruent by 90 deg rotation;\nskids: Rz180; 4 struts congruent (measured)", "arms, cassettes, skids: one body each, placed\nby App::Link (rotation / translation only)", "~SAME", GREEN),
]


def comparison():
    fig, ax = canvas()
    title(ax, "Concept B: Blender model vs FreeCAD master differ in layout",
          "Same concept and motor spacing, different plates, battery location, hatch and skids. Sources: STL bboxes, freecad_B_dump.json, ENGINEERING_COMPARISON.md, dim_meta.json.")
    x0 = 4; cols = [(x0, 27), (x0 + 28, 55), (x0 + 83, 54), (x0 + 136, 16)]
    y = 12.5
    ax.add_patch(FancyBboxPatch((x0, y), 152, 4.6, boxstyle="round,pad=0,rounding_size=0.8", fc=PANEL2, ec=LINE, lw=1.2, zorder=2))
    for (cx, cw), t, c in zip(cols, ["Attribute", "Blender Concept B (18 printed solids)", "FreeCAD master (13 instances)", "Verdict"], [MUTED, CYAN, GREEN, MUTED]):
        ax.text(cx + 1.2, y + 2.4, t, color=c, fontsize=12.5, fontweight="bold", va="center", zorder=3)
    y += 5.4; rh = 5.05
    for i, (a, b, f, v, vc) in enumerate(ROWS):
        ax.add_patch(Rectangle((x0, y), 152, rh - 0.4, fc=PANEL if i % 2 == 0 else BG, ec="none", zorder=1))
        ax.text(cols[0][0] + 1.2, y + rh / 2 - 0.2, a, color=TXT, fontsize=11.5, fontweight="bold", va="center", zorder=3)
        ax.text(cols[1][0] + 1.2, y + rh / 2 - 0.2, b, color=TXT, fontsize=10.2, va="center", zorder=3, linespacing=1.3)
        ax.text(cols[2][0] + 1.2, y + rh / 2 - 0.2, f, color=TXT, fontsize=10.2, va="center", zorder=3, linespacing=1.3)
        ax.text(cols[3][0] + 1.2, y + rh / 2 - 0.2, v, color=vc, fontsize=10.5, fontweight="bold", va="center", zorder=3)
        y += rh
    ax.add_patch(FancyBboxPatch((x0, 80.6), 152, 7.2, boxstyle="round,pad=0,rounding_size=1.0", fc=PANEL2, ec=AMBER, lw=1.4, zorder=2))
    ax.text(x0 + 2, 82.9, "Which model is the source of truth is a DESIGN DECISION (risk R-14, not yet approved).", color=AMBER, fontsize=12.5, fontweight="bold", va="center", zorder=3)
    ax.text(x0 + 2, 85.8, "Recommended: FreeCAD master (parametric, passes the geometric checks in validation_B, drawings in this PDR). Renders and CG/inertia shown elsewhere in this deck describe the Blender layout.",
            color=TXT, fontsize=10.8, va="center", zorder=3)
    footer(ax, "Concept geometry only: no tolerances, no structural analysis, hardware dimensions are PLACEHOLDER / CANDIDATE. Dated 2026-12-20.", 89.8)
    save(fig, f"{OUT}/13_layout_comparison.png")


if __name__ == "__main__":
    modularity(); comparison(); print("done")
