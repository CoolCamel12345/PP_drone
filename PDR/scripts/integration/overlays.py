"""Plan/section overlay drawings, to scale, from the FreeCAD dump (integ_geom). matplotlib mathtext for equations.
Outputs PDR/figures/diagrams/14_integration_overlays.png and 14a..14e. Printed geometry = dump sketches (fact);
component geometry = published values only; anything unpublished = amber dashed + 'TBD/placeholder'."""
import os, math, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, FancyArrowPatch
from shapely.geometry import Polygon, box, Point
from shapely.affinity import rotate, translate
import integ_geom as G

plt.rcParams.update({"font.family": ["Arial", "Helvetica", "DejaVu Sans"], "mathtext.fontset": "dejavusans"})
BG = "#0d0f12"; PANEL = "#14171c"; LINE = "#2a2f36"; TXT = "#e6e8eb"; MUTED = "#8b9199"
CYAN = "#3fd0e0"; AMBER = "#f2a93b"; GREEN = "#4cc38a"; RED = "#e5534b"; PART = "#3a3f47"; PART2 = "#555b65"
OUT = os.path.join(G.ROOT, "PDR", "figures", "diagrams")
N, S = G.compute(); P = G.P

def fig_ax(rect):
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=BG)
    ax = fig.add_axes(rect, facecolor=PANEL); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color(LINE)
    return fig, ax

def poly(ax, g, fc=PART, ec="#9aa1ab", lw=1.2, ls="-", alpha=None, z=2, hatch=None):
    gs = [g] if g.geom_type == "Polygon" else list(g.geoms)
    for p in gs:
        ax.add_patch(MPoly(np.array(p.exterior.coords), closed=True, fc=fc, ec=ec, lw=lw, ls=ls, alpha=alpha, zorder=z, hatch=hatch))
        for h in p.interiors:
            ax.add_patch(MPoly(np.array(h.coords), closed=True, fc=PANEL, ec=ec, lw=lw, zorder=z + .1))

def circ(ax, c, r, fc="none", ec=TXT, lw=1.2, ls="-", z=3, alpha=None):
    ax.add_patch(Circle(c, r, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z, alpha=alpha))

def txt(ax, x, y, s, c=TXT, fs=10, ha="left", va="center", z=9, bold=False, bg=True):
    ax.text(x, y, s, color=c, fontsize=fs, ha=ha, va=va, zorder=z, fontweight="bold" if bold else "normal",
            bbox=dict(fc=PANEL, ec="none", pad=1.2, alpha=.85) if bg else None)

def leader(ax, p, q, c=MUTED, lw=.9, z=8):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-", color=c, lw=lw, zorder=z, shrinkA=0, shrinkB=0))

def dim(ax, p, q, label, off=(0, 0), c=TXT, fs=9.5):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>", mutation_scale=9, color=c, lw=1.0, zorder=9, shrinkA=0, shrinkB=0))
    m = ((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1]); txt(ax, m[0], m[1], label, c=c, fs=fs, ha="center")

def header(fig, title, sub, tag):
    fig.text(.015, .965, title, color=TXT, fontsize=19, fontweight="bold", va="top")
    fig.text(.015, .925, sub, color=MUTED, fontsize=11.5, va="top")
    fig.text(.985, .965, tag, color=BG, fontsize=10, fontweight="bold", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.35", fc=AMBER, ec="none"))
    fig.text(.015, .012, "Printed geometry: FreeCAD Concept B master (read-only dump, PRELIMINARY concept geometry, not a released drawing). "
             "Component geometry: published values only (component_data.json). Amber dashed = unpublished / placeholder. SI units, mm.",
             color=MUTED, fontsize=8.6, va="bottom")

def side_panel(fig, x, y, w, h, lines, title="Findings"):
    ax = fig.add_axes([x, y, w, h], facecolor=PANEL); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    for s in ax.spines.values(): s.set_color(LINE)
    ax.text(.04, .97, title, color=TXT, fontsize=13, fontweight="bold", va="top")
    yy = .90
    for item in lines:
        s, c, fs, gap = (item + (TXT, 10, 0.0)[len(item) - 1:])[:4] if isinstance(item, tuple) else (item, TXT, 10, 0.0)
        n = s.count("\n") + 1
        ax.text(.04, yy, s, color=c, fontsize=fs, va="top", linespacing=1.35)
        yy -= (0.026 * n * fs / 10 + 0.018 + gap)
    return ax

def legend_items(ax, items, x, y, dy):
    for i, (col, ls, lab) in enumerate(items):
        yy = y - i * dy
        ax.plot([x, x + 6], [yy, yy], color=col, ls=ls, lw=2, zorder=9)
        txt(ax, x + 8, yy, lab, fs=9, bg=False)

# ----------------------------------------------------------------------------------------- overview
def overview():
    fig, ax = fig_ax([.015, .05, .4675, .83]); ax.set_xlim(-92, 92); ax.set_ylim(-92, 92)
    header(fig, "Plan-view integration overlay: purchased components imposed on the printed airframe",
           "Looking down (+Z). Plates 64 x 64 mm, arms and cassettes on the bottom plate, 4 motors at |x| = |y| = 46.7 mm.", "PRELIMINARY - TO SCALE")
    poly(ax, S["bot"], fc="#2a2e35", ec="#6b7280", z=1)
    for k in ("FL", "FR", "RL", "RR"):
        poly(ax, G.place(S["arm"], f"L_Arm_{k}"), fc=PART, z=2)
        cas = Polygon([(-13, -8), (13, -8), (13, 8), (-13, 8)]).buffer(-3).buffer(3)
        poly(ax, G.place(cas, f"L_MotorCassette_{k}"), fc=PART2, ec="#c0c6cf", z=3)
        mx, my = G.LINKS[f"L_MotorCassette_{k}"]["pos"][:2]
        circ(ax, (mx, my), P["motor_d"] / 2, ec=AMBER, lw=1.6, z=5, fc="#f2a93b30")
        circ(ax, (mx, my), 76.49 / 2, ec=AMBER, lw=1.0, ls="--", z=4)
    for sx in (1, -1):
        sk = box(-48, sx * 27 - 4, 48, sx * 27 + 4)
        poly(ax, sk, fc="none", ec="#6b7280", ls=":", z=1.5)
    poly(ax, S["hatch_out"], fc="#9aa1ab", ec="#cfd4da", alpha=.18, z=6)
    poly(ax, S["hatch_cav"], fc="none", ec="#cfd4da", ls="--", lw=.8, z=6)
    for e in S["ears"]: poly(ax, e, fc="#9aa1ab", ec="#cfd4da", alpha=.18, z=6)
    ax.add_patch(Rectangle((-32, -14), 64, 28, fc="none", ec=GREEN, lw=1.6, ls="--", zorder=7))
    ax.add_patch(Rectangle((-16, -16), 32, 32, fc="none", ec=AMBER, lw=1.4, ls="--", zorder=7))
    for sx in (1, -1):
        for sy in (1, -1): ax.plot(sx * 13, sy * 13, "s", ms=5, color=CYAN, zorder=8)
    # hatch to prop clearance
    c = (46.7, 46.7); hp = S["hatch_out"]
    from shapely.ops import nearest_points
    b, a = nearest_points(Point(c), hp)
    q1 = np.array([a.x, a.y]); u = q1 - np.array(c); u /= np.linalg.norm(u)
    q0 = np.array(c) + u * 38.245
    dim(ax, tuple(q0), tuple(q1), r"$3.757$ mm", off=(14, -6), c=RED, fs=10.5)
    ax.plot([c[0] + 38.245 * math.cos(2.4), c[0] + 38.245 * math.cos(2.4)], [0, 0], alpha=0)
    txt(ax, 46.7, 46.7, "dia 19.9", c=AMBER, fs=8, ha="center")
    txt(ax, 70, 8, r"prop $\varnothing$76.49", c=AMBER, fs=8.5)
    txt(ax, -30, -22, "battery 64 x 28 (under top plate)", c=GREEN, fs=8.5, ha="left")
    txt(ax, -15, 19.5, "FC placeholder 32 x 32 (TBD)", c=AMBER, fs=8.5, ha="left")
    txt(ax, -24, -80, "skid footprint 96 x 8 (dotted)", c=MUTED, fs=8.5, ha="left")
    side_panel(fig, .50, .05, .485, .83, [
        ("Colour key", TXT, 12, 0), ("", TXT, 6, -.02),
        ("grey fill / outline: printed parts (PLA, FreeCAD master)", "#cfd4da", 9.5, 0),
        ("amber: propulsion (motor dia 19.9, prop dia 76.49) and any\nunpublished / placeholder envelope", AMBER, 9.5, 0),
        ("green dashed: battery 64 x 28 (BAT-01)", GREEN, 9.5, 0),
        ("cyan squares: published AIO 26 x 26 mount pattern", CYAN, 9.5, 0.01),
        ("Numeric interface checks (all from the dump)", TXT, 12, 0),
        (r"FC posts: $\pm 13$ mm  $\Rightarrow$ pitch 26.0 vs published 26 : MATCH", TXT, 9.5, 0),
        (r"Cassette M2 holes: $\pm 4.5$ mm $\Rightarrow$ pitch 9.0 vs published 9 : MATCH", TXT, 9.5, 0),
        (r"Hatch to prop plan clearance $=42.002-38.245=3.757$ mm", RED, 9.5, 0),
        (r"Prop to prop (adjacent) gap $=93.4-76.49=16.91$ mm", TXT, 9.5, 0),
        ("Prop plane z = 20.4 lies inside the hatch z-range 13.5 to 26.1:\nthe plan gap is the only separation (verify).", RED, 9.5, 0.01),
        ("Hole diameters: AIO unpublished; motor 2.0 published,\nprinted 2.2 (assumed clearance)", AMBER, 9.5, 0.01),
        ("Not claimed", TXT, 12, 0),
        ("No wiring route, no fit verification, no flight/thrust claim.\nAIO outline and hole diameter are not published; the\nsquare is a placeholder.", MUTED, 9.2, 0),
    ])
    fig.savefig(os.path.join(OUT, "14_integration_overlays.png")); plt.close(fig)

# ----------------------------------------------------------------------------------------- cassette
def cassette():
    fig, ax = fig_ax([.015, .05, .56, .83]); ax.set_xlim(-20, 20); ax.set_ylim(-14.5, 14.5)
    # use a wider aspect: scale so 40 x 29 fills
    header(fig, "Motor cassette (printed C1) with iFlight XING2 1404 imposed", "Cassette-local frame, arm axis along +x, looking down. Cassette 26 x 16 x 3 mm base + dia 14 x 2 mm boss; arm tip at +14 mm.", "PRELIMINARY - TO SCALE")
    arm = Polygon([(-9.5 - 20, -6), (14, -6), (14, 6), (-9.5 - 20, 6)]); arm = Polygon([(-20, -6), (12.0, -6), (14, -4), (14, 4), (12, 6), (-20, 6)])
    poly(ax, arm, fc="#23272e", ec="#6b7280", ls="--", lw=1, z=1)
    cas = Polygon([(-13, -8), (13, -8), (13, 8), (-13, 8)]).buffer(-3).buffer(3, quad_segs=16)
    poly(ax, cas, fc=PART, ec="#c0c6cf", z=2)
    for x in (-9.5, 9.5): circ(ax, (x, 0), 1.7, fc=PANEL, ec="#c0c6cf", z=4)
    circ(ax, (0, 0), 7.0, fc=PART2, ec="#c0c6cf", z=3); circ(ax, (0, 0), 3.5, fc=PANEL, ec="#c0c6cf", z=4)
    circ(ax, (0, 0), 19.9 / 2, ec=AMBER, lw=2, fc="#f2a93b18", z=5)
    circ(ax, (0, 0), .75, ec=AMBER, fc=AMBER, z=6)
    for sx in (1, -1):
        for sy in (1, -1):
            circ(ax, (4.5 * sx, 4.5 * sy), 1.1, fc="none", ec="#c0c6cf", z=6, lw=1.2)
            circ(ax, (4.5 * sx, 4.5 * sy), 1.0, fc="none", ec=CYAN, z=7, lw=1.6)
    ax.plot([-4.5, 4.5, 4.5, -4.5, -4.5], [-4.5, -4.5, 4.5, 4.5, -4.5], color=CYAN, lw=.8, ls=":", zorder=7)
    # dims
    dim(ax, (-4.5, -11.3), (4.5, -11.3), r"$9.0$ pitch (published 9)", off=(0, -1.4), c=CYAN)
    dim(ax, (-9.5, 11.2), (9.5, 11.2), r"$19.0$ arm M3 bolts (printed)", off=(0, 1.3))
    txt(ax, 10.3, -2.5, r"motor $\varnothing$19.9", c=AMBER, fs=9.5)
    txt(ax, -19.5, -10.8, "arm (A1) beneath, dashed", c=MUTED, fs=9)
    # zoom inset of breakout
    ins = fig.add_axes([.60, .47, .37, .41], facecolor=PANEL); ins.set_aspect("equal"); ins.set_xticks([]); ins.set_yticks([])
    for s in ins.spines.values(): s.set_color(AMBER)
    ins.set_xlim(2.0, 8.8); ins.set_ylim(2.0, 8.8)
    circ(ins, (0, 0), 7.0, fc=PART2, ec="#c0c6cf", lw=1.5, z=2)
    circ(ins, (0, 0), 3.5, fc=PANEL, ec="#c0c6cf", z=3)
    circ(ins, (4.5, 4.5), 1.1, fc=PANEL, ec=RED, lw=2, z=5); circ(ins, (4.5, 4.5), 1.0, ec=CYAN, lw=1.5, z=6)
    ins.plot([4.5], [4.5], "+", color=CYAN, ms=8, zorder=7)
    # cassette base visible beyond the boss
    ins.add_patch(Rectangle((-20, -20), 40, 40, fc="#2e333b", ec="none", zorder=1))
    ins.set_title("Detail: M2 hole at r = 6.364 vs boss r = 7.0", color=TXT, fontsize=10, loc="left")
    txt(ins, 2.3, 8.3, r"hole outer reach $=6.364+1.1=7.464$ mm", c=RED, fs=9.5)
    txt(ins, 2.3, 7.55, r"boss $r=7.0$ : notches boss edge by $0.464$ mm", c=RED, fs=9.5)
    txt(ins, 2.3, 2.5, "(printed M2 hole is 2.2 assumed; motor 2.0 published)", c=MUTED, fs=8.5)
    side_panel(fig, .60, .05, .385, .40, [
        (r"Hole centre radius $=\sqrt{2}\times4.5=6.364$ mm", TXT, 9.8, 0),
        (r"Hole to bore wall $=6.364-1.1-3.5=1.764$ mm", TXT, 9.8, 0),
        (r"Stack at M2 holes $=3+2=5$ mm; supplied M2x5 gives no", AMBER, 9.8, 0),
        ("net thread past cassette top; M2x7 at most 2 mm.", AMBER, 9.8, 0),
        ("Motor thread depth is NOT published: unverified.", AMBER, 9.8, .01),
        ("M2 holes lie over solid arm A1 (nearest arm hole 6.7 mm away):", RED, 9.8, 0),
        ("screw access from below is blocked; insertion path undesigned.", RED, 9.8, 0),
        (r"M3 cassette bolts at $9.5$ mm sit under the motor ($r=9.95$); gap", RED, 9.8, 0),
        (r"below motor bell $=0.5-(-1.5)=2.0$ mm vs M3 socket head 3 mm (ISO 4762).", RED, 9.8, .01),
        (r"Pitch check: $9.0-9=0$ : MATCH (pattern only)", CYAN, 9.8, 0),
        (r"Shaft $\varnothing$1.5, protrusion 4 mm vs hub 5.5 mm: retention", AMBER, 9.8, 0),
        ("not published; prop_gap 1.5 mm is an assumption.", AMBER, 9.8, 0),
    ], title="Cassette interface checks")
    fig.savefig(os.path.join(OUT, "14a_overlay_cassette_motor.png")); plt.close(fig)

# ----------------------------------------------------------------------------------------- top plate
def topplate():
    fig, ax = fig_ax([.015, .05, .58, .83]); ax.set_xlim(-45, 45); ax.set_ylim(-37, 37)
    header(fig, "Top plate (printed P2) + hatch (printed H1) with AIO FC pattern imposed", "Looking down. FC posts dia 5 x 3 mm at (+/-13, +/-13). Hatch cavity 32.8 mm across flats, ceiling z = 24.5 mm.", "PRELIMINARY - TO SCALE")
    poly(ax, S["top"], fc="#2a2e35", ec="#9aa1ab", z=1)
    for (c, r) in G.circles("TopPlate", "Sk_plan001"): circ(ax, c, r, fc=PANEL, ec="#9aa1ab", z=2)
    for r in G.loops(G.sk_polygon("TopPlate", "Sk_plan001")):
        if r.area < 100: poly(ax, r, fc=PANEL, ec="#9aa1ab", z=2)
    poly(ax, S["hatch_out"], fc="#9aa1ab", ec="#cfd4da", alpha=.14, z=3)
    poly(ax, S["hatch_cav"], fc="none", ec="#cfd4da", ls="--", lw=1.0, z=3)
    for e in S["ears"]: poly(ax, e, fc="#9aa1ab", ec="#cfd4da", alpha=.14, z=3)
    for sx in (1, -1):
        for sy in (1, -1):
            circ(ax, (13 * sx, 13 * sy), 2.5, fc=PART2, ec="#c0c6cf", z=4); circ(ax, (13 * sx, 13 * sy), 1.1, fc=PANEL, ec="#c0c6cf", z=5)
            circ(ax, (13 * sx, 13 * sy), 1.4, fc="none", ec=CYAN, lw=1.5, z=6)
    ax.plot([-13, 13, 13, -13, -13], [-13, -13, 13, 13, -13], color=CYAN, lw=1, ls=":", zorder=6)
    ax.add_patch(Rectangle((-16, -16), 32, 32, fc="#f2a93b12", ec=AMBER, lw=1.6, ls="--", zorder=6))
    txt(ax, -15, -18.4, "AIO outline PLACEHOLDER 32 x 32 (not published; real board is non-square with a power tab)", c=AMBER, fs=8.5)
    dim(ax, (-13, -21.7), (13, -21.7), r"$26.0$ posts (published $26$)", off=(0, -1.8), c=CYAN)
    txt(ax, 0, 27.0, "hatch lug holes dia 3.4 at y = +/-24 (match top-plate holes)", c="#cfd4da", fs=8.5, ha="center")
    txt(ax, 22, 13.5, "strap slot 3 x 16", c=MUTED, fs=8.5); leader(ax, (22, 12.3), (22, 8.2))
    txt(ax, -29, 28.6, "arm clamp bolts (x4 arms)", c=MUTED, fs=8.5)
    # corner inset
    ins = fig.add_axes([.62, .50, .36, .38], facecolor=PANEL); ins.set_aspect("equal"); ins.set_xticks([]); ins.set_yticks([])
    for s in ins.spines.values(): s.set_color(AMBER)
    ins.set_xlim(14.9, 17.1); ins.set_ylim(14.9, 17.1)
    poly(ins, S["hatch_cav"].buffer(0), fc="#9aa1ab", ec="none", alpha=0, z=1)
    cav = S["hatch_cav"]; ins.add_patch(Rectangle((10, 10), 20, 20, fc="#23272e", ec="none", zorder=0))
    poly(ins, cav, fc="#0d0f12", ec="#cfd4da", ls="--", lw=1.6, z=2)
    ins.add_patch(Rectangle((-16, -16), 32, 32, fc="#f2a93b33", ec=AMBER, lw=1.8, ls="--", zorder=3))
    ins.set_title("Detail: FC placeholder corner vs hatch cavity chamfer", color=TXT, fontsize=10, loc="left")
    txt(ins, 15.0, 16.85, r"corner $x+y=32.0$ vs cavity $31.737$ mm", c=RED, fs=9)
    txt(ins, 15.0, 16.5, r"legs $0.263$ mm: $4\times\frac{1}{2}(0.263)^2\times8=1.1$ mm$^3$", c=RED, fs=9)
    side_panel(fig, .62, .05, .365, .43, [
        (r"FC posts $\pm13$ mm : pitch $26.0-26=0$ : MATCH (pattern)", CYAN, 9.8, 0),
        ("AIO hole diameter NOT published (printed 2.2 assumed);", AMBER, 9.8, 0),
        ("AIO outline and height NOT published.", AMBER, 9.8, .01),
        (r"Vertical: posts top $z=16.5$, FC placeholder $z=16.5$ to $24.5$,", TXT, 9.8, 0),
        (r"cavity ceiling $z=24.5$ : clearance $0.0$ mm (placeholder", RED, 9.8, 0),
        ("height 8 mm is a placeholder, not published).", RED, 9.8, .01),
        ("Hatch retention: 2 x M3 lugs at (0, +/-24); thread/insert TBD.", TXT, 9.8, 0),
    ], title="Top-plate interface checks")
    fig.savefig(os.path.join(OUT, "14b_overlay_topplate_fc.png")); plt.close(fig)

# ----------------------------------------------------------------------------------------- bottom plate
def bottomplate():
    fig, ax = fig_ax([.015, .05, .60, .83]); ax.set_xlim(-60, 60); ax.set_ylim(-40, 40)
    header(fig, "Bottom plate (printed P1) with battery, strap slots and skid bolt pattern imposed", "Looking down. Battery 64 x 28 x 20 mm sits on the plate between two rails (30 mm gap, 56 mm long, 4 mm tall).", "PRELIMINARY - TO SCALE")
    poly(ax, S["bot"], fc="#2a2e35", ec="#9aa1ab", z=1)
    for (c, r) in G.circles("BottomPlate", "Sk_plan"): circ(ax, c, r, fc=PANEL, ec="#9aa1ab", z=2)
    for r in G.loops(G.sk_polygon("BottomPlate", "Sk_plan")):
        if r.area < 100: poly(ax, r, fc=PANEL, ec="#9aa1ab", z=2)
    for r in S["rails"]: poly(ax, r, fc=PART2, ec="#c0c6cf", z=3)
    for k in ("FL", "FR", "RL", "RR"): poly(ax, G.place(S["arm"], f"L_Arm_{k}"), fc="none", ec="#6b7280", ls="--", lw=.9, z=2.5)
    ax.add_patch(Rectangle((-32, -14), 64, 28, fc="#4cc38a22", ec=GREEN, lw=2, zorder=4))
    for sx in (1, -1):
        for sy in (1, -1):
            ax.add_patch(Rectangle((sx * 14 - 1.7, sy * 27 - 1.7), 3.4, 3.4, fc="none", ec="none"))
    sk = box(-48, 23, 48, 31); poly(ax, sk, fc="none", ec="#8b9199", ls=":", z=2.6); poly(ax, box(-48, -31, 48, -23), fc="none", ec="#8b9199", ls=":", z=2.6)
    for sx in (22, -22):
        ax.plot([sx, sx], [-5, 5], color=GREEN, lw=4, solid_capstyle="butt", zorder=6, alpha=.9)
    txt(ax, 22, -8.2, "strap 10 mm wide (published)", c=GREEN, fs=8.2, ha="center"); txt(ax, 22, -10.2, "route / thickness TBD", c=AMBER, fs=8.2, ha="center")
    for sx in (1, -1):
        ax.add_patch(FancyArrowPatch((sx * 32, 0), (sx * 45, 0), arrowstyle="-|>", mutation_scale=14, color=AMBER, lw=1.6, ls="--", zorder=8))
    txt(ax, 33, 5.5, "XT30 / balance lead exit:\nTBD (no cutout; pack ends\nflush with plate ends)", c=AMBER, fs=8.2)
    dim(ax, (-42, -14), (-42, 14), "", c=GREEN); txt(ax, -42, -17.4, r"$28.0$ pack", c=GREEN, fs=9, ha="center")
    dim(ax, (-37, -15), (-37, 15), "", c=TXT); txt(ax, -37, 17.8, r"$30.0$ rail gap", c=TXT, fs=9, ha="center")
    dim(ax, (-32, -35.5), (32, -35.5), r"$64.0$ pack length = plate length", off=(0, -2.2), c=GREEN)
    txt(ax, -58, 28.5, r"side clearance $(30-28)/2=1.0$ mm", c=RED, fs=8.5)
    txt(ax, 16, 36, "skid bolts (14, +/-27)  M3, skid footprint 96 x 8 dotted", c="#cfd4da", fs=8.5, ha="center")
    txt(ax, 34, 20, "arm A1 (dashed)", c=MUTED, fs=8.5)
    side_panel(fig, .635, .05, .35, .83, [
        (r"Battery side clearance $(30-28)/2=1.0$ mm per side", RED, 9.8, 0),
        (r"but parameter batt_clear $=3$ mm per side implies a", RED, 9.8, 0),
        (r"$28+2\times3=34$ mm gap: MISMATCH (rails at 30 mm).", RED, 9.8, .015),
        (r"Pack length $64$ = plate length $64$: ends flush, 0 mm", TXT, 9.8, 0),
        ("overhang; leads exit at the plate ends (not designed).", AMBER, 9.8, .015),
        (r"Pack height $20$ vs bay $21$ mm: $1.0$ mm above pack.", TXT, 9.8, 0),
        ("Strap: width 10 mm published; slot 3 x 16 mm gives\n3 mm margin each side; thickness unpublished; no\nrouting drawn.", AMBER, 9.8, .015),
        (r"Skid: plate holes $(\pm14,\pm27)$ = skid bolts $x=\pm14$", CYAN, 9.8, 0),
        ("at y offset 27 mm: MATCH (internal printed-part match).", CYAN, 9.8, .015),
        (r"Arm clamp post to rail gap $0.713$ mm, post to pack $3.713$ mm.", TXT, 9.8, 0),
        ("Battery balance-lead type is not stated by the seller.", AMBER, 9.8, 0),
    ], title="Bottom-plate interface checks")
    fig.savefig(os.path.join(OUT, "14c_overlay_bottomplate_battery.png")); plt.close(fig)

# ----------------------------------------------------------------------------------------- side stack
def stack():
    fig, ax = fig_ax([.015, .12, .60, .72]); ax.set_xlim(-74, 74); ax.set_ylim(-40, 33)
    header(fig, "Side stack-up (XZ projection) of printed parts and purchased components", "Looking along +y. Projection only: motors/props are on the diagonals, so overlaps in this view are not plan overlaps.", "PRELIMINARY - TO SCALE")
    def rect(x0, x1, z0, z1, fc=PART, ec="#9aa1ab", ls="-", lw=1.2, z=2, a=None):
        ax.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, fc=fc, ec=ec, ls=ls, lw=lw, zorder=z, alpha=a))
    rect(-32, 32, -13.5, -10.5, fc="#2a2e35")           # bottom plate
    rect(-32, 32, 10.5, 13.5, fc="#2a2e35")             # top plate
    for sx in (1, -1):
        rect(sx * 28 - (0 if sx > 0 else -0), sx * 28, -10.5, -6.5, fc=PART2)
    rect(-32, 32, -10.5, 9.5, fc="#4cc38a30", ec=GREEN, lw=2, z=3)                        # battery
    for x in (-13, 13): rect(x - 2.5, x + 2.5, 13.5, 16.5, fc=PART2, ec="#c0c6cf", z=4)  # fc posts
    rect(-16, 16, 16.5, 24.5, fc="#f2a93b22", ec=AMBER, ls="--", lw=1.6, z=5)             # FC placeholder
    rect(-18, 18, 13.5, 26.1, fc="#9aa1ab12", ec="#cfd4da", lw=1.0, z=4)                  # hatch outer
    rect(-16.4, 16.4, 13.5, 24.5, fc="none", ec="#cfd4da", ls="--", lw=.9, z=4)           # cavity
    # skid profile
    prof = G.loops(G.sk_polygon("Skid", "Sk_profile"))[0]
    pts = np.array(prof.exterior.coords) + np.array([0, -35.5]); ax.add_patch(MPoly(pts, closed=True, fc=PART, ec="#9aa1ab", zorder=2))
    # motors (projected at x = +/-46.7), props
    for sx in (1, -1):
        cx = 46.7 * sx
        rect(cx - 9.95, cx + 9.95, .5, 18.9, fc="#f2a93b33", ec=AMBER, lw=1.5, z=3)
        rect(cx - 13, cx + 13, -4.5, 0.5, fc=PART2, ec="#c0c6cf", z=3)
        rect(cx - 13, cx + 13, -10.5, -4.5, fc="#23272e", ec="#6b7280", ls="--", z=2)
        ax.plot([cx - 38.245, cx + 38.245], [20.4, 20.4], color=AMBER, lw=1.4, ls="--", zorder=6)
        rect(cx - .75, cx + .75, 18.9, 22.9, fc=AMBER, ec=AMBER, z=6)
    txt(ax, 73, 23.5, "prop plane z = 20.4 (assumed gap), disc dia 76.49", c=AMBER, fs=8.5, ha="right")
    txt(ax, 73, 11, "motor dia 19.9 x 18.4", c=AMBER, fs=8.5, ha="right")
    txt(ax, 73, -2, "cassette C1", c="#c0c6cf", fs=8.5, ha="right"); txt(ax, 73, -8, "arm A1 (dashed)", c=MUTED, fs=8.5, ha="right")
    # z annotations at left
    for z, lab in [(-35.5, "-35.5 skid underside"), (-13.5, "-13.5 plate underside"), (-10.5, "-10.5 plate top"),
                   (13.5, "13.5 top plate top")]:
        ax.plot([-74, -62], [z, z], color=MUTED, lw=.6, zorder=1); txt(ax, -73.5, z + 1.4, f"{lab}", c=MUTED, fs=7.6, bg=False)
    ax.annotate("", xy=(0, 24.5), xytext=(0, 26.1), arrowprops=dict(arrowstyle="-", color=RED, lw=1)); 
    txt(ax, 0, 29.3, r"roof $1.6$ ; FC top = cavity ceiling $24.5$ (clearance $0.0$)", c=RED, fs=8.8, ha="center")
    txt(ax, -31, 5, "battery 64 x 20", c=GREEN, fs=9); txt(ax, 0, 21.0, "FC placeholder\n8 mm (TBD)", c=AMBER, fs=8, ha="center")
    txt(ax, 8, 4.0, r"pack top to top plate $=1.0$ mm", c=GREEN, fs=8.4, ha="left")
    side_panel(fig, .635, .05, .35, .83, [
        ("Stack-up (global z, mm)", TXT, 11.5, 0),
        ("skid underside -35.5; skid top -13.5", TXT, 9.8, 0),
        ("bottom plate -13.5 to -10.5; rails to -6.5", TXT, 9.8, 0),
        ("battery -10.5 to 9.5 (published 20 mm tall)", GREEN, 9.8, 0),
        ("top plate 10.5 to 13.5; FC posts to 16.5", TXT, 9.8, 0),
        ("FC placeholder 16.5 to 24.5 (height TBD)", AMBER, 9.8, 0),
        ("hatch 13.5 to 26.1, cavity ceiling 24.5", TXT, 9.8, 0),
        ("motor top 18.9; shaft tip 22.9 (published 4 mm)", AMBER, 9.8, 0),
        ("prop plane 20.4 = motor top + 1.5 (assumed gap)", AMBER, 9.8, .02),
        ("Prop plane lies inside the hatch z-range 13.5 to 26.1,", RED, 9.8, 0),
        ("so the 3.757 mm plan gap is the sole separation.", RED, 9.8, .02),
        ("Hub 5.5 mm vs shaft protrusion 4 mm: retention not published.", AMBER, 9.8, 0),
    ], title="Vertical interface checks")
    fig.savefig(os.path.join(OUT, "14d_overlay_side_stack.png")); plt.close(fig)

# ----------------------------------------------------------------------------------------- table
def table():
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=BG)
    header(fig, "Interface verification table: printed geometry vs published component data", "Computed by PDR/scripts/integration/integ_geom.py from the FreeCAD dump; values in mm unless stated. Pattern match is NOT a fit verification.", "PRELIMINARY")
    rows = [
        ("Interface", "Printed (dump)", "Published", "Result", "Note"),
        ("AIO FC mount pitch, 4 posts (P2)", "26.0 x 26.0", "26 x 26", "MATCH", "hole dia unpublished; printed 2.2 assumed"),
        ("Motor M2 pattern on cassette (C1)", "9.0 x 9.0", "9 x 9", "MATCH", "motor hole 2.0 pub.; printed 2.2 assumed"),
        ("M2 hole vs boss edge (C1)", "reach 7.464", "boss r 7.0", "FINDING", "0.464 mm notch; wall to bore 1.764"),
        ("Motor body vs seat boss", "boss dia 14.0", "motor dia 19.9", "INFO", "motor overhangs boss; seating on boss"),
        ("Stack at M2 holes vs screws", "5 mm", "M2x5, M2x7 incl.", "UNVERIFIED", "motor thread depth not published"),
        ("Cassette-to-arm M3 pitch", "19.0 (arm holes 22.544, 41.544)", "internal", "MATCH", "printed-to-printed"),
        ("Battery rail gap vs pack width", "30.0 (1.0 / side)", "28 (seller)", "FINDING", "batt_clear param = 3 / side (34)"),
        ("Battery length vs plate length", "64 = 64, 0 overhang", "64 (seller)", "INFO", "lead exit not designed"),
        ("Bay height vs pack height", "21 (1.0 spare)", "20 (seller)", "OK", "strap/lead in this 1 mm TBD"),
        ("Strap slot vs strap width", "3 x 16", "10 wide (thk n/p)", "UNVERIFIED", "route and thickness unpublished"),
        ("FC placeholder vs hatch cavity", "overlap 1.1 mm3; 0.0 vertical", "outline/height n/p", "FINDING", "placeholder only; not an FC fact"),
        ("M2 screw access to C1 holes", "arm A1 solid beneath", "n/a (path)", "FINDING", "from below blocked; no M2 holes in arm"),
        ("M3 head under motor bell", "gap 2.0 mm", "M3 head 3 mm (ISO 4762)", "FINDING", "cassette bolts at 9.5 mm are under motor"),
        ("Hatch to prop (plan)", "3.757", "prop dia 76.49", "FINDING", "prop plane inside hatch z-range"),
        ("Prop hub vs shaft protrusion", "prop_gap 1.5 (assumed)", "hub 5.5; shaft 4", "UNVERIFIED", "retention not published"),
        ("Skid bolts vs plate holes", "x +/-14, y +/-27", "internal", "MATCH", "printed-to-printed"),
        ("Hatch lugs vs top-plate holes", "y +/-24", "internal", "MATCH", "thread/insert TBD"),
    ]
    colx = [.015, .30, .50, .64, .75]; y = .872; dy = .0425
    cc = {"MATCH": GREEN, "FINDING": RED, "UNVERIFIED": AMBER, "INFO": MUTED, "OK": GREEN}
    for i, r in enumerate(rows):
        yy = y - i * dy
        if i == 0:
            fig.patches.append(Rectangle((.01, yy - .022), .98, .044, fc=PANEL, ec=LINE, transform=fig.transFigure))
        for j, s in enumerate(r):
            col = TXT if i == 0 or j != 3 else cc.get(s, TXT)
            fig.text(colx[j], yy, s, color=col, fontsize=10.5, fontweight="bold" if (i == 0 or j == 3) else "normal", va="center")
        if i: fig.add_artist(plt.Line2D([.01, .99], [yy - .0235] * 2, color=LINE, lw=.6))
    fig.text(.015, .075, r"$\Delta_{FC}=26.0-26=0$ mm      $\Delta_{M2}=9.0-9=0$ mm      $g_{hatch-prop}=42.002-38.245=3.757$ mm",
             color=TXT, fontsize=11.5)
    fig.text(.015, .04, r"hatch plan gap: distance from prop centre $(46.7,\,46.7)$ to hatch chamfer line $x+y=34$ is $(93.4-34)/\sqrt{2}=42.002$ mm",
             color=MUTED, fontsize=10)
    fig.savefig(os.path.join(OUT, "14e_interface_table.png")); plt.close(fig)

if __name__ == "__main__":
    overview(); cassette(); topplate(); bottomplate(); stack(); table(); print("ok")
