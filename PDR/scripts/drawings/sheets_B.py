"""Concept B printed-part drawing sheets (PNG dark 1920x1080 + white A3 PDF pages) from the FreeCAD master dump.
Usage:  python sheets_B.py            (needs views_B.json from extract_views_B.py)
Source of record: PDR/supporting/mechanical/freecad_B_dump.json (Params sheet, sketch geometry, BRep bbox/volume).
No dimension is typed in from outside the dump: values come from Params (aliases) or sketch geometry; the
checks against the part-local STLs are in verify_drawings_B.py."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import *
from matplotlib.backends.backend_pdf import PdfPages

ROOT = "/Users/warrenschindler/Documents/PP_drone/PP_drone"
DUMP = json.load(open(f"{ROOT}/PDR/supporting/mechanical/freecad_B_dump.json"))
VIEWS = json.load(open(f"{ROOT}/PDR/mechanical/drawings/data/views_B.json"))
OUTDIR = f"{ROOT}/PDR/mechanical/drawings"
RHO = 1.24  # g/cm3 PLA (project assumption; 100 % infill upper bound)

# ---- parameters ---------------------------------------------------------------------------------------------
PAR = {}; CMT = {}
for r in DUMP["params"][1:]:
    PAR[r["A"]] = float(r["B"]); CMT[r["A"]] = r.get("D", "") or ""
UNVERIFIED = ("PLACEHOLDER", "CANDIDATE", "ASSUMPTION")


def status_of(deps):
    """'amber' if any dependency alias is flagged PLACEHOLDER/CANDIDATE/ASSUMPTION in the Params sheet."""
    for a in deps:
        if a == "MESH":
            return "amber", "concept mesh (not in master CAD)"
        if any(u in CMT.get(a, "") for u in UNVERIFIED):
            return "amber", f"{a}: {CMT[a]}"
    st = []
    for a in deps:
        c = CMT.get(a, "")
        st.append(f"{a}: {c}" if c else f"{a}: (no status flag)")
    return "cyan", "; ".join(st) if st else "geometry-derived"


# ---- part catalogue -------------------------------------------------------------------------------------------
PARTS = [
    dict(id="B-01", name="BottomPlate", dump="BottomPlate", stl="BottomPlate.stl", qty=1, title="BOTTOM PLATE"),
    dict(id="B-02", name="TopPlate", dump="TopPlate", stl="TopPlate.stl", qty=1, title="TOP PLATE"),
    dict(id="B-03", name="Hatch", dump="Hatch", stl="Hatch.stl", qty=1, title="SERVICE HATCH"),
    dict(id="B-04", name="Arm", dump="Arm", stl="Arm.stl", qty=4, title="ARM (CLAMP-POST TYPE)"),
    dict(id="B-05", name="MotorCassette", dump="Cassette", stl="MotorCassette.stl", qty=4, title="MOTOR CASSETTE"),
    dict(id="B-06", name="Skid", dump="Skid", stl="Skid.stl", qty=2, title="BOLT-ON SKID"),
]
BYNAME = {p["name"]: p for p in PARTS}
for p in PARTS:
    b = DUMP["bodies"][p["dump"]]
    p["vol_mm3"] = b["volume_mm3"]; p["bbox"] = b["bbox"]
    p["mass_g"] = b["volume_mm3"] * RHO / 1000.0
    bb = b["bbox"]; p["size"] = [bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]]

MANIFEST_DIMS = []   # filled by D*() helpers


class Ctx:
    """per-sheet drawing context that both draws and records each annotated dimension"""

    def __init__(self, S, part, views):
        self.S = S; self.part = part; self.V = views; self.rows = []; self.sched = []; self.scale_txt = ""; self.s = 1

    def _rec(self, view, kind, label, value, deps, extra=None):
        c, why = status_of(deps)
        row = dict(part_id=self.part["id"], part=self.part["name"], view=view, kind=kind, label=label,
                   value_mm=None if value is None else round(float(value), 4), status="PLACEHOLDER/CANDIDATE/ASSUMPTION"
                   if c == "amber" else "SPEC/derived", color=c, depends_on=list(deps), basis=why)
        if extra: row.update(extra)
        self.rows.append(row)
        return c

    def hd(self, vn, x1, x2, y1, y2, at, text, deps, label, value, **kw):
        c = self._rec(vn, "linear", label, value, deps, dict(text=text, axis="x", span_mm=round(abs(x2 - x1), 4), coords=[x1, x2]))
        self.V[vn].hdim(x1, x2, y1, y2, at, text, c, **kw)

    def vd(self, vn, y1, y2, x1, x2, at, text, deps, label, value, **kw):
        c = self._rec(vn, "linear", label, value, deps, dict(text=text, axis="y", span_mm=round(abs(y2 - y1), 4), coords=[y1, y2]))
        self.V[vn].vdim(y1, y2, x1, x2, at, text, c, **kw)

    def ad(self, vn, p1, p2, off, text, deps, label, value):
        c = self._rec(vn, "aligned", label, value, deps, dict(text=text, span_mm=round(math.hypot(p2[0] - p1[0], p2[1] - p1[1]), 4), coords=[list(p1), list(p2)]))
        self.V[vn].adim(p1, p2, off, text, c)

    def ld(self, vn, xy, to, text, deps, label, value=None, ha="left", extra=None):
        ex = dict(extra or {}); ex["text"] = text
        c = self._rec(vn, "callout", label, value, deps, ex)
        self.V[vn].leader(xy, to, text, c, ha=ha)

    def feat(self, letter, text, deps, label=None, value=None, count=None):
        c, why = status_of(deps)
        self.sched.append(dict(text=text, color=c, deps=list(deps)))
        self._rec("schedule", "feature", label or text, value, deps, dict(count=count, text=text))


def S_(c, y):  # helper for readability
    return c


# ---- sheet frame --------------------------------------------------------------------------------------------
DISC = "CONCEPT GEOMETRY - NOT RELEASED - NO TOLERANCES - hardware-dependent dimensions are PLACEHOLDER/CANDIDATE"


def frame(S, part, sheet_no, n_sheets, ctx, mesh=False, notes=None):
    T = S.T; W, H = S.W, S.H; k = S.k; fs = S.fs
    # header
    hh = 0.058 * H
    S.rect(0, H - hh, W, hh, fc="panel", ec="grid", lw=0.8, z=1)
    S.text(0.014 * W, H - hh / 2, f"{part['id']}   {part['title']}", c="line", size=fs * 1.55, weight="bold")
    sub = f"PP Drone Concept B  |  part-local frame  |  third-angle projection  |  units: mm"
    S.text(0.014 * W + S.tw(f"{part['id']}   {part['title']}", fs * 1.55, "bold") + 26 * k, H - hh / 2, sub, c="muted", size=fs * 0.95)
    tagc = "amber" if mesh else "green"
    tag = "CONCEPT MESH - NOT IN MASTER CAD - LOWER CONFIDENCE" if mesh else "SOURCE: FreeCAD master (Params + BRep)"
    S.chip(W - 0.014 * W, H - hh / 2, tag, c=tagc, size=fs * 0.9, ha="right")
    # title block
    tb_h = 0.125 * H; x0 = 0.012 * W; x1 = W - 0.012 * W; y0 = 0.012 * H
    S.rect(x0, y0, x1 - x0, tb_h, fc="panel", ec="line", lw=1.0, z=1)
    wfr = [0.27, 0.07, 0.05, 0.07, 0.15, 0.05, 0.08, 0.06, 0.20]
    lab = ["TITLE", "PART ID", "QTY", "MATERIAL", "MASS (100 % INFILL BOUND)", "UNITS", "SCALE", "SHEET", "SOURCE / REV"]
    cw = [f * (x1 - x0) for f in wfr]; cw[-1] += (x1 - x0) - sum(cw)
    mass = part["mass_g"]
    sc = ctx.scale_txt
    val = [f"{part['title']}  ({part['name']})" if not mesh else f"{part['title']}  ({part['name']}, concept mesh)",
           part["id"], f"{part['qty']}", "PLA (assumed)", f"{mass:.2f} g each  (upper bound)", "mm", sc,
           f"{sheet_no} / {n_sheets}", "2026-12-20  rev: draft"]
    row_h = tb_h * 0.56
    xx = x0
    for i, (w, l, v) in enumerate(zip(cw, lab, val)):
        S.line((xx, y0 + tb_h - row_h * 0.0), (xx, y0 + tb_h - row_h * 1.0 + 0) if False else (xx, y0 + tb_h * 0.44), c="grid", lw=0.7)
        S.text(xx + 5 * k, y0 + tb_h - 11 * k, l, c="muted", size=fs * 0.68)
        S.text(xx + 5 * k, y0 + tb_h * 0.72, v, c="line", size=fs * 0.95 if i not in (0,) else fs * 1.0,
               weight="bold" if i in (0, 1) else "normal")
        xx += w
    S.line((x0, y0 + tb_h * 0.44), (x1, y0 + tb_h * 0.44), c="grid", lw=0.7)
    S.text(x0 + 6 * k, y0 + tb_h * 0.29, DISC, c="amber", size=fs * 0.98, weight="bold")
    S.text(x0 + 6 * k, y0 + tb_h * 0.12,
           "Units: mm.  Mass = " + r"$\rho V$" + f" with {RHO} g/cm" + r"$^{3}$" + " PLA on the BRep volume; NOT slicer output.  "
           "Drawn from the FreeCAD master; no tolerances, fits, surface finish or structural allowables are specified.  "
           "Checked: none.  Approved: none.", c="muted", size=fs * 0.82)
    return dict(da=(0.012 * W, y0 + tb_h + 0.012 * H, 0.742 * W, H - hh - 0.012 * H))


def panel(S, part, ctx, mesh=False, extra_lines=None):
    T = S.T; W, H = S.W, S.H; k = S.k; fs = S.fs
    x0 = 0.752 * W; x1 = W - 0.012 * W; yt = H - 0.058 * H - 0.012 * H
    y_bot = 0.125 * H + 0.024 * H
    S.rect(x0, y_bot, x1 - x0, yt - y_bot, fc="panel", ec="grid", lw=0.8, z=1, r=4 * k)
    y = yt - 14 * k
    px = x0 + 12 * k
    S.text(px, y, "PART DATA", c="muted", size=fs * 0.8, weight="bold"); y -= 20 * k
    def row(a, b, c="line"):
        nonlocal y
        S.text(px, y, a, c="muted", size=fs * 0.9); S.text(x1 - 12 * k, y, b, c=c, size=fs * 0.95, ha="right"); y -= 19 * k
    row("Instances (qty)", f"{part['qty']}", "green")
    row("Material", "PLA (assumed)")
    sz = part["size"]
    bb_amber = mesh or any(r.get("color") == "amber" and r.get("value_mm") is not None and any(abs(r["value_mm"] - z) < 0.05 for z in sz)
                           for r in ctx.rows)
    row("Bounding box X x Y x Z", f"{fmt(sz[0])} x {fmt(sz[1])} x {fmt(sz[2])} mm", "amber" if bb_amber else "cyan")
    row("Volume (" + ("mesh" if mesh else "BRep") + ")", f"{part['vol_mm3'] / 1000:.3f} cm" + r"$^{3}$")
    m = part["mass_g"]
    S.text(px, y, r"$m \leq \rho V = 1.24\ \mathrm{g\,cm^{-3}}\times " + f"{part['vol_mm3'] / 1000:.3f}" +
           r"\ \mathrm{cm^{3}} = " + f"{m:.2f}" + r"\ \mathrm{g}$", c="line", size=fs * 0.98); y -= 19 * k
    S.text(px, y, "100 % infill upper bound, not slicer output", c="muted", size=fs * 0.82, italic=True); y -= 22 * k
    if part["qty"] > 1:
        S.text(px, y, r"$\Sigma$" + f" {part['qty']} x {m:.3f} g = {m * part['qty']:.3f} g in assembly", c="line",
               size=fs * 0.92); y -= 22 * k
    S.line((x0 + 8 * k, y + 6 * k), (x1 - 8 * k, y + 6 * k), c="grid", lw=0.6); y -= 10 * k
    S.text(px, y, "FEATURE SCHEDULE", c="muted", size=fs * 0.8, weight="bold"); y -= 20 * k
    for i, f in enumerate(ctx.sched):
        lines = f["text"].split("\n")
        S.text(px, y, chr(65 + i), c="bg", size=fs * 0.8, weight="bold", ha="center", bg=f["color"], z=9)
        for j, ln in enumerate(lines):
            S.text(px + 16 * k, y, ln, c=f["color"], size=fs * 0.92); y -= 17 * k
        y -= 3 * k
    y -= 4 * k
    S.line((x0 + 8 * k, y + 8 * k), (x1 - 8 * k, y + 8 * k), c="grid", lw=0.6); y -= 8 * k
    S.text(px, y, "LEGEND", c="muted", size=fs * 0.8, weight="bold"); y -= 18 * k
    for c, t in (("cyan", "SPEC / derived / design dimension"),
                 ("amber", "depends on PLACEHOLDER / CANDIDATE /\nASSUMPTION (or mesh-measured)"),
                 ("green", "instance count")):
        S.line((px, y), (px + 22 * k, y), c=c, lw=2.2 * T["lw"])
        for j, ln in enumerate(t.split("\n")):
            S.text(px + 30 * k, y, ln, c="line", size=fs * 0.88); y -= 16 * k
        y -= 2 * k
    S.line((px, y), (px + 22 * k, y), c="hid", lw=1.0, ls=(0, (3.2, 2.4)))
    S.text(px + 30 * k, y, "hidden edge", c="line", size=fs * 0.88); y -= 20 * k
    for t in (extra_lines or []):
        for ln in t.split("\n"):
            S.text(px, y, ln, c="muted", size=fs * 0.82); y -= 15 * k
        y -= 3 * k


def label_view(S, v, text, where="bl", c="muted"):
    k = S.k
    l, r, b, t = v.pad
    S.text(v.L() - l, v.B() - b + 2 * k, text, c=c, size=S.fs * 0.9, weight="bold", ha="left", va="bottom")


def make_views(S, part, cells, s, pads, iso_scale=None, iso_hid=False):
    out = {}
    for vn, cell in cells.items():
        d = VIEWS[part["name"]][vn]
        sc = s if vn != "iso" else (iso_scale or s)
        out[vn] = View(S, d, cell, sc, name=vn, hid=(vn != "iso") or iso_hid, pad=pads.get(vn, (0, 0, 0, 0)))
    return out


def fit_scale(S, part, cells, pads, ortho=("top", "front", "right")):
    best = 1e9
    for vn in ortho:
        d = VIEWS[part["name"]][vn]
        a = np.array([p for l in d["vis"] for p in l])
        w = a[:, 0].max() - a[:, 0].min(); h = a[:, 1].max() - a[:, 1].min()
        c = cells[vn]; l, r, b, t = pads.get(vn, (0, 0, 0, 0))
        best = min(best, (c[2] - c[0] - l - r) / w, (c[3] - c[1] - b - t) / h)
    return best


def fit_iso(S, part, cell, pad=40):
    d = VIEWS[part["name"]]["iso"]
    a = np.array([p for l in d["vis"] for p in l])
    w = a[:, 0].max() - a[:, 0].min(); h = a[:, 1].max() - a[:, 1].min()
    return min((cell[2] - cell[0] - 2 * pad * S.k) / w, (cell[3] - cell[1] - 2 * pad * S.k) / h)


def sub(da, fr):
    """sub-rectangle of drawing area from fractions (x0,y0,x1,y1)"""
    x0, y0, x1, y1 = da
    return (x0 + fr[0] * (x1 - x0), y0 + fr[1] * (y1 - y0), x0 + fr[2] * (x1 - x0), y0 + fr[3] * (y1 - y0))


def iso_stamp(S, v):
    S.text(v.L(), v.B() - 16 * S.k, "ISOMETRIC (NTS)", c="muted", size=S.fs * 0.9, weight="bold")


# =====================================================================================================================
# per-part builders: each returns Ctx with rows/schedule. They draw into S given the drawing area.
# =====================================================================================================================


def scale_txt(S, s):
    if S.T["name"] == "light":
        r = s * 420.0 / S.W            # paper mm per part mm (A3 = 420 mm wide)
        return f"{fmt(r, 2)} : 1 (ortho)"
    return "see A3 PDF"


def layout(S, part, da, fr, pads, iso_pad=40, iso_hid=False):
    k = S.k
    cells = {n: sub(da, f) for n, f in fr.items()}
    pads = {n: tuple(p * k for p in v) for n, v in pads.items()}
    s = fit_scale(S, part, cells, pads)
    c = Ctx(S, part, make_views(S, part, cells, s, pads, iso_scale=fit_iso(S, part, cells["iso"], iso_pad), iso_hid=iso_hid))
    c.s = s; c.scale_txt = scale_txt(S, s)
    for n, v in c.V.items():
        v.draw(iso=(n == "iso"))
        label_view(S, v, {"top": "TOP (+Z view)", "front": "FRONT (-Y view)", "right": "RIGHT (+X view)", "iso": ""}[n], "tl")
    iso_stamp(S, c.V["iso"])
    return c


def sym_marks(c, vn):
    """centre-lines at x=0 / y=0 for a view whose horizontal axis is x/y"""
    pass


# ---------------------------------------------------------------------------------------------------------------------
def build_plate(S, part, da, top):
    k = S.k
    fr = {"top": (0.0, 0.27, 0.58, 1.0), "front": (0.0, 0.0, 0.50, 0.26), "right": (0.50, 0.0, 1.0, 0.26),
          "iso": (0.58, 0.30, 1.0, 1.0)}
    pads = {"top": (130, 125, 75, 80), "front": (85, 70, 70, 55), "right": (60, 80, 70, 60)}
    c = layout(S, part, da, fr, pads)
    T, F, R = c.V["top"], c.V["front"], c.V["right"]
    h = 6 if top else 7
    # ---- top view
    c.hd("top", -32, 32, -32, -32, T.B() - 45 * k, "64", ["plate_L"], "plate length X", 64)
    c.vd("top", -32, 32, 32, 32, T.R() + 45 * k, "64", ["plate_W"], "plate width Y (deviation from spec 46)", 64)
    c.ld("top", (30.5, 30.5), (T.R() + 6 * k, T.Tp() + 34 * k), "C3 x 45\u00b0 (4x)", ["plate_chamf"], "corner chamfer", 3)
    a = 34 - 4; b = 34 + 4
    p1 = (21.2133, -21.2133); p2 = (26.87018, -26.87018)
    c.ad("top", p1, p2, 30 * k, "8", ["post_sp"], "arm clamp hole pitch (on 45\u00b0 diagonal)", 8)
    c.ld("top", (-26.87018, 26.87018), (T.L() - 14 * k, T.Tp() + 34 * k), "8x \u00d83.4 THRU", ["m3_clear_d"],
         "arm clamp holes", 3.4, ha="right", extra=dict(count=8, centres_mm="(+/-21.213, +/-21.213), (+/-26.870, +/-26.870); radius 30.0 and 38.0"))
    c.hd("top", -22, 22, 21.2, 21.2, 0, "", [], "", None) if False else None
    if not top:
        c.hd("top", -14, 14, 27 + 1.7, 27 + 1.7, T.Tp() + 38 * k, "28", ["skid_up_x"], "skid hole pitch X", 28)
        c.vd("top", -27, 27, 14, 14, T.P(8.5, 0)[0], "54", ["skid_y"], "skid hole pitch Y", 54)
        c.ld("top", (14, -27), (T.R() + 6 * k, T.B() - 36 * k + 0), "4x \u00d83.4 THRU (skid bolts)", ["m3_clear_d"],
             "skid bolt holes", 3.4, extra=dict(count=4, centres_mm="(+/-14, +/-27)"))
        # rails
        c.hd("top", -28, 28, 17, 17, T.P(0, 18.9)[1], "56", ["rail_L"], "battery rail length", 56)
        c.vd("top", 15, 17, -28, -28, T.P(-30.6, 0)[0], "2", ["rail_w"], "battery rail width", 2, outside=True)
        c.vd("top", -15, 15, 0, 0, T.P(-8, 0)[0], "30", ["battery_W", "rail_w"], "clear gap between rails (battery_W + 2)", 30)
    else:
        c.hd("top", -13, 13, 13 + 2.5, 13 + 2.5, T.Tp() + 38 * k, "26", ["fc_pattern"], "FC post pattern (square)", 26)
        c.vd("top", -24, 24, 0, 0, T.P(-7, 0)[0], "48", ["hatch_lug_y"], "hatch lug hole pitch", 48)
        c.ld("top", (0, 24), (T.P(0, 0)[0] + 40 * k, T.Tp() + 34 * k + 22 * k), "2x \u00d83.4 THRU (hatch lugs)", ["m3_clear_d"],
             "hatch lug holes", 3.4, extra=dict(count=2, centres_mm="(0, +/-24)"))
        c.ld("top", (-13, -13), (T.L() - 14 * k, T.P(0, -17)[1]), "4x \u00d82.2 THRU", ["m2_clear_d"], "FC mount holes", 2.2, ha="right",
             extra=dict(count=4, centres_mm="(+/-13, +/-13)"))
        c.ld("top", (13, -13 - 2.5 * 0.7), (T.R() + 6 * k, T.B() - 36 * k), "4x \u00d85 posts, 3 high", ["fc_post_d", "fc_post_h"], "FC standoff posts", 5,
             extra=dict(count=4, height_mm=3))
    # strap slots (both plates)
    c.vd("top", -8, 8, 23.5, 23.5, T.P(28.6, 0)[0], "16", ["strap_L"], "strap slot length", 16)
    c.hd("top", 0, 22, 0, 0, T.P(0, 0 if top else -11.5)[1], "22", ["strap_x"], "strap slot centre X", 22)
    c.ld("top", (-23.5, 0), (T.L() - 14 * k, T.P(0, 0)[1] - 14 * k), "2x SLOT 3 x 16", ["strap_w", "strap_L"], "strap slots", None, ha="right",
         extra=dict(count=2, size_mm="3 x 16", centres_mm="(+/-22, 0)"))
    # ---- front view
    c.hd("front", -32, 32, 0, 0, F.B() - 42 * k, "64", ["plate_L"], "plate length X", 64)
    c.vd("front", 0, h, 32, 28 if not top else 13 + 2.5, F.R() + 42 * k, str(h), ["plate_t", "rail_h"] if not top else ["plate_t", "fc_post_h"],
         "overall height Z", h)
    c.vd("front", 0, 3, -32, -32, F.L() - 38 * k, "3", ["plate_t"], "plate thickness", 3, outside=True)
    if not top:
        c.vd("front", 3, 7, -32, -28, F.L() - 38 * k, "4", ["rail_h"], "rail height", 4, outside=True)
        c.hd("front", -28, 28, 7, 7, F.Tp() + 28 * k, "56", ["rail_L"], "battery rail length", 56)
    else:
        c.vd("front", 3, 6, -32, -15.5, F.L() - 38 * k, "3", ["fc_post_h"], "FC post height", 3, outside=True)
        c.hd("front", -15.5, -10.5, 6, 6, F.Tp() + 28 * k, "\u00d85", ["fc_post_d"], "FC post diameter", 5)
    # ---- right view
    c.hd("right", -32, 32, 0, 0, R.B() - 42 * k, "64", ["plate_W"], "plate width Y", 64)
    if not top:
        c.hd("right", -15, 15, 7, 7, R.Tp() + 28 * k, "30", ["battery_W", "rail_w"], "clear gap between rails", 30)
        c.hd("right", 15, 17, 7, 7, R.Tp() + 52 * k, "2", ["rail_w"], "battery rail width", 2, outside=True)
    c.vd("right", 0, h, 32, 17 if not top else 15.5, R.R() + 40 * k, str(h), ["plate_t", "rail_h"] if not top else ["plate_t", "fc_post_h"],
         "overall height Z", h)
    # ---- schedule
    c.feat("A", "8x \u00d83.4 THRU arm clamp (r = 30.0 / 38.0\non 45\u00b0 diagonals, 8 pitch)", ["m3_clear_d", "clamp_r", "post_sp"], "arm clamp holes", 3.4, 8)
    if not top:
        c.feat("B", "4x \u00d83.4 THRU skid bolts (+/-14, +/-27)", ["m3_clear_d", "skid_up_x", "skid_y"], "skid bolt holes", 3.4, 4)
        c.feat("C", "2x slot 3 x 16 THRU, centres x = +/-22", ["strap_w", "strap_L", "strap_x"], "strap slots", None, 2)
        c.feat("D", "2x battery rail 56 x 2 x 4 high at y = +/-16\n(edges +/-15 / +/-17; clear gap 30)", ["rail_L", "rail_w", "rail_h", "battery_W"], "battery rails", None, 2)
        c.feat("E", "4x corner chamfer 3 x 45\u00b0", ["plate_chamf"], "chamfer", 3, 4)
    else:
        c.feat("B", "2x \u00d83.4 THRU hatch lugs (0, +/-24)", ["m3_clear_d", "hatch_lug_y"], "hatch lug holes", 3.4, 2)
        c.feat("C", "4x FC post \u00d85 x 3 high at (+/-13, +/-13)\nwith \u00d82.2 THRU (26 x 26 pattern)", ["fc_post_d", "fc_post_h", "fc_pattern", "m2_clear_d"], "FC posts + holes", None, 4)
        c.feat("D", "2x slot 3 x 16 THRU, centres x = +/-22", ["strap_w", "strap_L", "strap_x"], "strap slots", None, 2)
        c.feat("E", "4x corner chamfer 3 x 45\u00b0", ["plate_chamf"], "chamfer", 3, 4)
    return c


def build_hatch(S, part, da):
    k = S.k
    fr = {"top": (0.0, 0.40, 0.45, 1.0), "front": (0.0, 0.0, 0.45, 0.38), "right": (0.47, 0.0, 1.0, 0.38),
          "iso": (0.47, 0.40, 1.0, 1.0)}
    pads = {"top": (150, 100, 80, 85), "front": (95, 70, 70, 60), "right": (95, 70, 70, 60)}
    c = layout(S, part, da, fr, pads)
    T, F, R = c.V["top"], c.V["front"], c.V["right"]
    c.hd("top", -18, 18, -16, -16, T.B() - 45 * k, "36", ["hatch_half"], "body width X (octagon)", 36)
    c.vd("top", -29, 29, 5, 5, T.R() + 45 * k, "58", ["hatch_half", "hatch_lug_y"], "overall length Y incl. lugs", 58)
    c.hd("top", -5, 5, 29, 29, T.Tp() + 32 * k, "10", ["hatch_lug_y"], "lug width", 10)
    c.vd("top", -24, 24, 0, 0, T.P(-11.5, 0)[0], "48", ["hatch_lug_y"], "lug hole pitch", 48)
    c.ld("top", (0, 24), (T.L() - 14 * k, T.P(0, 24)[1] + 6 * k), "2x \u00d83.4 THRU", ["m3_clear_d"], "lug holes", 3.4, ha="right",
         extra=dict(count=2, centres_mm="(0, +/-24)"))
    c.ld("top", (-17, 17), (T.L() - 14 * k, T.P(0, 17)[1] - 10 * k), "C2 x 45\u00b0 (4x)", ["hatch_half"], "octagon corner chamfer", 2, ha="right")
    c.hd("top", -7, 0, 8, 8, T.P(0, 11.5)[1], "7", [], "vent pitch", 7) if False else None
    c.hd("top", 0, 7, 8, 8, T.P(0, 11.5)[1], "7", ["hatch_half"], "vent pitch (3 vents at x = -7, 0, 7)", 7)
    c.vd("top", -8, 8, 8.2, 8.2, T.P(11.5, 0)[0], "16", ["hatch_half"], "vent length", 16)
    c.ld("top", (-7, -8), (T.L() - 14 * k, T.P(0, -10)[1]), "3x SLOT 2.4 x 16\nTHRU roof", ["hatch_wall"], "roof vents", None, ha="right",
         extra=dict(count=3, size_mm="2.4 x 16", centres_mm="x = -7, 0, 7; y = 0"))
    c.hd("front", -18, 18, 0, 0, F.B() - 42 * k, "36", ["hatch_half"], "body width X", 36)
    c.hd("front", -16.4, 16.4, 11, 11, F.Tp() + 30 * k, "32.8", ["hatch_half", "hatch_wall"], "inner cavity width X", 32.8)
    c.vd("front", 0, 12.6, -18, -18, F.L() - 40 * k, "12.6", ["fc_post_h", "fc_stack_h", "hatch_wall"], "overall height (post + stack + wall)", 12.6)
    c.vd("front", 0, 11, 16.4, 16.4, F.R() + 38 * k, "11", ["fc_post_h", "fc_stack_h"], "cavity depth (open at Z = 0)", 11)
    c.vd("front", 11, 12.6, 18, 18, F.R() + 38 * k + 42 * k, "1.6", ["hatch_wall"], "roof / wall thickness", 1.6, outside=True)
    c.hd("right", -29, 29, 0, 0, R.B() - 42 * k, "58", ["hatch_lug_y"], "overall length Y", 58)
    c.hd("right", -18, 18, 12.6, 12.6, R.Tp() + 28 * k, "36", ["hatch_half"], "body width Y", 36)
    c.vd("right", 0, 3, 29, 29, R.R() + 38 * k, "3", ["hatch_ear_t"], "lug thickness", 3, outside=True)
    c.vd("right", 0, 12.6, -18, -18, R.L() - 40 * k, "12.6", ["fc_post_h", "fc_stack_h", "hatch_wall"], "overall height", 12.6)
    c.feat("A", "Octagonal shell 36 x 36 x 12.6 high,\nchamfer 2 x 45\u00b0 (4x); wall 1.6", ["hatch_half", "hatch_wall", "fc_post_h", "fc_stack_h"], "shell", None, 1)
    c.feat("B", "Cavity 32.8 x 32.8 x 11 deep, open at Z = 0\n(sized for FC stack 8 high, 32 outline)", ["hatch_half", "hatch_wall", "fc_stack_h", "fc_outline"], "cavity", None, 1)
    c.feat("C", "2x lug 10 x 12 x 3 thick, \u00d83.4 THRU at y = +/-24", ["m3_clear_d", "hatch_lug_y", "hatch_ear_t"], "lugs + holes", None, 2)
    c.feat("D", "3x vent slot 2.4 x 16 THRU roof, pitch 7", ["hatch_wall"], "roof vents", None, 3)
    return c


def build_arm(S, part, da):
    k = S.k
    fr = {"top": (0.0, 0.57, 0.66, 1.0), "front": (0.0, 0.02, 0.66, 0.56), "right": (0.67, 0.02, 1.0, 0.50),
          "iso": (0.66, 0.52, 1.0, 1.0)}
    pads = {"top": (135, 150, 150, 75), "front": (105, 70, 75, 85), "right": (95, 75, 75, 85)}
    c = layout(S, part, da, fr, pads)
    T, F, R = c.V["top"], c.V["front"], c.V["right"]
    u_end = PAR["arm_u_end"]; mu = PAR["motor_u"]
    c.hd("top", 0, mu, -6, -6, T.B() - 52 * k, fmt(mu), ["motor_xy", "clamp_r"], "origin (clamp centre) to motor axis", mu)
    c.hd("top", 0, u_end, -6, -6, T.B() - 88 * k, fmt(u_end), ["motor_xy", "clamp_r", "cass_L"], "origin to arm tip", u_end)
    c.hd("top", -7.5, u_end, -6, -6, T.B() - 108 * k, fmt(u_end + 7.5), [], "overall X incl. post (bbox)", u_end + 7.5) if False else None
    c.hd("top", -4, 4, 3.5, 3.5, T.Tp() + 36 * k, "8", ["post_sp"], "clamp post pitch", 8)
    c.hd("top", 9.5, 9.5 + 7.5438, 2, 2, T.Tp() + 36 * k, "7.54", ["post_sp", "post_d", "cass_L", "motor_xy", "clamp_r"], "lightening slot length", 7.5438)
    c.hd("top", mu - 9.5, mu + 9.5, 1.7, 1.7, T.Tp() + 36 * k, "19", ["cass_bolt_sp"], "cassette bolt pitch", 19)
    c.vd("top", -6, 6, 42.0438, 42.0438, T.R() + 46 * k, "12", ["arm_w"], "arm width", 12)
    c.vd("top", -3.5, 3.5, -4, -4, T.L() - 34 * k, "7", ["post_d"], "root width", 7, outside=True)
    c.vd("top", -2, 2, 17.0438, 17.0438, T.P(19.2, 0)[0], "4", ["slot_w"], "slot width", 4, outside=True)
    c.ld("top", (44, 4), (T.R() + 10 * k, T.Tp() + 34 * k), "C4 x 45\u00b0 tip\nR1.5 fillets", ["arm_tip_chamf"], "tip chamfer", 4)
    c.ld("top", (41.5438, 0), (T.R() + 10 * k, T.B() - 24 * k), "2x \u00d83.4 THRU\n(cassette bolts)", ["m3_clear_d"], "cassette bolt holes", 3.4,
         extra=dict(count=2, centres_mm="x = 22.544, 41.544 (motor axis 32.044 +/- 9.5); y = 0"))
    c.ld("top", (-4, 0), (T.L() - 14 * k, T.Tp() + 24 * k), "2x \u00d83.4 THRU\n(clamp bolts)", ["m3_clear_d"], "clamp bolt holes", 3.4, ha="right",
         extra=dict(count=2, centres_mm="x = -4, +4; y = 0"))
    # centreline at origin
    T.centreline((0, -8.5), (0, 8.5), ext=6 * k)
    S.text(T.P(0, 0)[0], T.P(0, -8.7)[1] - 2 * k, "ORIGIN", c="muted", size=S.fs * 0.8, ha="center", va="top")
    c.hd("front", -7.5, 7.5, 21, 21, F.Tp() + 30 * k, "", [], "", None) if False else None
    c.hd("front", 0.5, 7.5, 21, 21, F.Tp() + 30 * k, "\u00d87", ["post_d"], "clamp post diameter", 7)
    c.vd("front", 0, 21, -7.5, -7.5, F.L() - 40 * k, "21", ["bay_gap"], "post height = bay_gap (plate spacing assumption)", 21)
    c.vd("front", 0, 6, u_end, u_end, F.R() + 40 * k, "6", ["arm_t"], "arm thickness", 6)
    c.hd("front", -7.5, u_end, 0, 0, F.B() - 40 * k, fmt(u_end + 7.5), ["motor_xy", "clamp_r", "cass_L", "post_d", "post_sp"], "overall length incl. post (bbox)", u_end + 7.5)
    c.hd("right", -6, 6, 0, 0, R.B() - 40 * k, "12", ["arm_w"], "arm width", 12)
    c.hd("right", -3.5, 3.5, 21, 21, R.Tp() + 30 * k, "\u00d87", ["post_d"], "clamp post diameter", 7)
    c.vd("right", 0, 21, 6, 3.5, R.R() + 40 * k, "21", ["bay_gap"], "post height", 21)
    c.vd("right", 0, 6, -6, -6, R.L() - 40 * k, "6", ["arm_t"], "arm thickness", 6, outside=True)
    c.feat("A", "Arm plate 46.04 x 12 x 6 from origin to tip;\nroot 7 wide at x = -4, full width from x = -1", ["motor_xy", "clamp_r", "cass_L", "arm_w", "arm_t"], "arm plate", None, 1)
    c.feat("B", "2x clamp post \u00d87 x 21 high at x = +/-4\n(pitch 8), each with \u00d83.4 THRU", ["post_d", "bay_gap", "post_sp", "m3_clear_d"], "clamp posts + holes", None, 2)
    c.feat("C", "2x \u00d83.4 THRU cassette bolts, x = 22.54 / 41.54\n(motor axis x = 32.04, pitch 19)", ["m3_clear_d", "cass_bolt_sp", "motor_xy", "clamp_r"], "cassette bolt holes", 3.4, 2)
    c.feat("D", "Lightening slot 4 x 7.54 THRU, x = 9.5 to 17.04", ["slot_w", "post_sp", "post_d", "cass_L"], "slot", None, 1)
    c.feat("E", "Tip chamfer 4 x 45\u00b0; R1.5 on chamfer corners", ["arm_tip_chamf"], "tip", 4, 2)
    return c


def build_cassette(S, part, da):
    k = S.k
    fr = {"top": (0.0, 0.40, 0.56, 1.0), "front": (0.0, 0.0, 0.56, 0.38), "right": (0.58, 0.0, 1.0, 0.38),
          "iso": (0.58, 0.40, 1.0, 1.0)}
    pads = {"top": (170, 190, 100, 95), "front": (100, 60, 70, 70), "right": (95, 60, 70, 70)}
    c = layout(S, part, da, fr, pads)
    T, F, R = c.V["top"], c.V["front"], c.V["right"]
    c.hd("top", -13, 13, -8, -8, T.B() - 38 * k, "26", ["cass_L"], "cassette length X", 26)
    c.vd("top", -8, 8, -13, -13, T.L() - 76 * k, "16", ["cass_W"], "cassette width Y", 16)
    c.hd("top", -9.5, 9.5, -1.7, -1.7, T.B() - 76 * k, "19", ["cass_bolt_sp"], "M3 bolt pitch", 19)
    c.hd("top", -4.5, 4.5, 4.5 + 1.1, 4.5 + 1.1, T.Tp() + 36 * k, "9", ["motor_pattern"], "motor screw pattern (square)", 9)
    c.vd("top", -4.5, 4.5, -4.5 - 1.1, -4.5 - 1.1, T.L() - 36 * k, "9", ["motor_pattern"], "motor screw pattern (square)", 9)
    ys = T.P(0, 0)[1]
    c.ld("top", (4.5, -4.5), (T.R() + 34 * k, ys - 70 * k), "4x \u00d82.2 THRU (M2)", ["m2_clear_d", "motor_pattern"], "motor screw holes", 2.2,
         extra=dict(count=4, centres_mm="(+/-4.5, +/-4.5)"))
    c.ld("top", (-9.5, 0), (T.L() - 10 * k, T.Tp() + 26 * k), "2x \u00d83.4 THRU\n(arm bolts)", ["m3_clear_d", "cass_bolt_sp"], "arm bolt holes", 3.4, ha="right",
         extra=dict(count=2, centres_mm="(+/-9.5, 0)"))
    c.ld("top", (3.5, 0), (T.R() + 34 * k, ys), "\u00d87 bore THRU (placeholder)", ["bore_d"], "motor shaft / bell relief bore", 7)
    c.ld("top", (7 * 0.8660, 7 * 0.5), (T.R() + 34 * k, ys + 56 * k), "\u00d814 boss, 2 high", ["boss_d", "boss_h"], "motor seat boss", 14)
    c.ld("top", (12.12, 7.12), (T.R() + 34 * k, T.Tp() + 14 * k), "R3 corners (4x)", ["cass_t"], "corner fillet", 3)
    c.hd("front", -13, 13, 0, 0, F.B() - 40 * k, "26", ["cass_L"], "cassette length X", 26)
    c.vd("front", 0, 5, 13, 7, F.R() + 38 * k, "5", ["cass_t", "boss_h"], "overall height (base + boss)", 5)
    c.vd("front", 0, 3, -13, -13, F.L() - 36 * k, "3", ["cass_t"], "base thickness", 3, outside=True)
    c.vd("front", 3, 5, -13, -7, F.L() - 36 * k, "2", ["boss_h"], "boss height", 2, outside=True)
    c.hd("front", -7, 7, 5, 5, F.Tp() + 30 * k, "\u00d814", ["boss_d"], "boss diameter", 14)
    c.hd("right", -8, 8, 0, 0, R.B() - 40 * k, "16", ["cass_W"], "cassette width Y", 16)
    c.vd("right", 0, 5, 8, 7, R.R() + 38 * k, "5", ["cass_t", "boss_h"], "overall height", 5)
    c.feat("A", "Base plate 26 x 16 x 3, R3 corner fillets (4x)", ["cass_L", "cass_W", "cass_t"], "base", None, 1)
    c.feat("B", "2x \u00d83.4 THRU arm bolts at x = +/-9.5 (pitch 19)", ["m3_clear_d", "cass_bolt_sp"], "arm bolt holes", 3.4, 2)
    c.feat("C", "Motor seat boss \u00d814 x 2 high (top Z = 5)", ["boss_d", "boss_h"], "boss", None, 1)
    c.feat("D", "\u00d87 relief bore THRU (shaft / bell)", ["bore_d"], "bore", 7, 1)
    c.feat("E", "4x \u00d82.2 THRU (M2) on 9 x 9 square", ["m2_clear_d", "motor_pattern"], "motor screw holes", 2.2, 4)
    return c


def build_skid(S, part, da):
    k = S.k
    fr = {"top": (0.0, 0.76, 0.70, 1.0), "front": (0.0, 0.03, 0.70, 0.74), "right": (0.72, 0.03, 1.0, 0.45),
          "iso": (0.70, 0.47, 1.0, 1.0)}
    pads = {"top": (100, 100, 70, 70), "front": (100, 90, 130, 130), "right": (90, 70, 70, 70)}
    c = layout(S, part, da, fr, pads)
    T, F, R = c.V["top"], c.V["front"], c.V["right"]
    c.hd("top", -14, 14, 1.7, 1.7, T.Tp() + 30 * k, "28", ["skid_up_x"], "bolt pitch (upright centres)", 28)
    c.vd("top", -4, 4, 48, 48, T.R() + 40 * k, "8", ["skid_w"], "skid width Y", 8)
    c.ld("top", (14, 0), (T.P(14, 0)[0] + 28 * k, T.Tp() + 66 * k), "2x \u00d83.4 THRU (vertical)", ["m3_clear_d", "skid_up_x"], "skid bolt holes", 3.4,
         extra=dict(count=2, centres_mm="x = +/-14, y = 0"))
    c.hd("front", -48, 48, 0, 0, F.B() - 40 * k, "96", ["skid_L"], "overall length X", 96)
    c.hd("front", -44, 44, 0, 0, F.B() - 78 * k, "88", ["skid_L"], "flat bottom length", 88)
    c.vd("front", 0, 22, 19, 19, F.R() + 36 * k, "22", ["skid_H"], "overall height Z", 22)
    c.vd("front", 0, 5, -48, -48, F.L() - 36 * k, "5", ["skid_t"], "foot thickness", 5)
    c.hd("front", 9, 19, 22, 22, F.Tp() + 30 * k, "10", ["skid_up_w"], "upright width", 10)
    c.hd("front", -14, 14, 22, 22, F.Tp() + 66 * k, "28", ["skid_up_x"], "upright centre pitch", 28)
    c.ld("front", (14, 12), (F.P(14, 0)[0] + 34 * k, F.P(0, 12)[1] + 4 * k), "\u00d83.4 THRU", ["m3_clear_d"], "bolt holes (hidden)", 3.4)
    c.hd("right", -4, 4, 0, 0, R.B() - 40 * k, "8", ["skid_w"], "skid width Y", 8)
    c.vd("right", 0, 22, 4, 4, R.R() + 36 * k, "22", ["skid_H"], "overall height Z", 22)
    c.feat("A", "Profile 96 x 8 x 22 high (extruded 8 in Y);\nfoot 5 thick, flat bottom 88, 4 x 5 end bevels", ["skid_L", "skid_t", "skid_H", "skid_w"], "profile", None, 1)
    c.feat("B", "2x upright 10 wide, 17 above foot, centres\nx = +/-14 (pitch 28)", ["skid_up_w", "skid_up_x", "skid_H", "skid_t"], "uprights", None, 2)
    c.feat("C", "2x \u00d83.4 THRU vertical (through upright + foot)", ["m3_clear_d", "skid_up_x"], "bolt holes", 3.4, 2)
    return c


# =====================================================================================================================
# mesh-only parts (Blender concept, NOT in the FreeCAD master): dimensions measured from the STL only
# =====================================================================================================================
import meshlib as ML
from shapely.geometry import Polygon as SPoly
from shapely.ops import unary_union
STL = f"{ROOT}/Mechanical/stl/concept_B"


def _basis(d):
    d = np.array(d, float); d /= np.linalg.norm(d); look = -d
    up = np.array([0, 0, 1.0]) - np.dot([0, 0, 1.0], look) * look; up /= np.linalg.norm(up)
    return np.cross(look, up), up


MVIEW = {"top": ((1, 0, 0), (0, 1, 0)), "front": ((1, 0, 0), (0, 0, 1)), "right": ((0, 1, 0), (0, 0, 1))}


def mesh_local(path):
    v = ML.load(path); mn, mx = ML.bbox(v)
    sh = np.array([-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2]])
    return v + sh, sh, mn, mx


def mesh_views(v, ang=50.0):
    """returns dict view-> {vis: silhouette polylines (outer+inner rings), hid: feature edges (dashed)}; iso gets tris"""
    # edge dihedral feature edges
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-12
    v = v[ok]; n = n[ok] / ln[ok][:, None]
    edges = {}
    q = np.round(v, 4)
    for ti, t in enumerate(q):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            key = tuple(sorted((tuple(t[a]), tuple(t[b]))))
            edges.setdefault(key, []).append(ti)
    feat = []
    ca = math.cos(math.radians(ang))
    for key, tl in edges.items():
        if len(tl) == 1 or (len(tl) == 2 and np.dot(n[tl[0]], n[tl[1]]) < ca):
            feat.append(key)
    out = {}
    views = dict(MVIEW)
    for vn, (r, u) in views.items():
        r = np.array(r, float); u = np.array(u, float)
        tris = []
        for t in v:
            p = np.stack([t @ r, t @ u], 1)
            pol = SPoly(p)
            if pol.area > 1e-9 and pol.is_valid: tris.append(pol)
        uni = unary_union([t.buffer(0.01) for t in tris])
        rings = []
        geoms = [uni] if uni.geom_type == "Polygon" else list(uni.geoms)
        for g in geoms:
            rings.append([list(c) for c in g.exterior.coords])
            for it in g.interiors: rings.append([list(c) for c in it.coords])
        fe = [[[float(np.dot(a, r)), float(np.dot(a, u))], [float(np.dot(b, r)), float(np.dot(b, u))]] for a, b in feat]
        out[vn] = dict(vis=rings, hid=fe)
    r, u = _basis((1, -1, 1))
    look = -np.array((1, -1, 1.0)) / math.sqrt(3)
    tri2 = []; dep = []; shade = []
    L = np.array([0.35, -0.5, 0.8]); L /= np.linalg.norm(L)
    for t, nn in zip(v, n):
        tri2.append(np.stack([t @ r, t @ u], 1)); dep.append(float((t.mean(0)) @ look))
        shade.append(float(np.clip(np.dot(nn, L), 0, 1)))
    order = np.argsort(dep)[::-1]   # far first
    # silhouette + feature edges for iso (visible approximations: use edges whose both faces face the viewer)
    vis_e = []
    for key, tl in edges.items():
        if key in set() : pass
    fe_iso = []
    for key in feat:
        tl = edges[key]
        if any(np.dot(n[i], -look) > 0 for i in tl):
            a, b = key
            fe_iso.append([[float(np.dot(a, r)), float(np.dot(a, u))], [float(np.dot(b, r)), float(np.dot(b, u))]])
    uni_i = unary_union([SPoly(t).buffer(0.01) for t in tri2 if SPoly(t).area > 1e-9 and SPoly(t).is_valid])
    gi = [uni_i] if uni_i.geom_type == "Polygon" else list(uni_i.geoms)
    sil = []
    for g in gi:
        sil.append([list(c) for c in g.exterior.coords])
    fe_iso = fe_iso + sil
    out["iso"] = dict(vis=fe_iso, hid=[], tris=[tri2[i] for i in order], shade=[shade[i] for i in order])
    return out


MESHPARTS = [
    dict(id="B-07", name="BatteryTray", stl="B_battery_tray.stl", qty=1, title="BATTERY TRAY (CONCEPT MESH)", mesh=True),
    dict(id="B-08", name="SkidStrut", stl="B_skid_strut_LF.stl", qty=4, title="SKID STRUT (CONCEPT MESH)", mesh=True),
]
for p in MESHPARTS:
    v, sh, mn, mx = mesh_local(f"{STL}/{p['stl']}")
    p["vol_mm3"] = abs(ML.volume(v)); p["bbox"] = [-(mx - mn)[0] / 2, -(mx - mn)[1] / 2, 0, (mx - mn)[0] / 2, (mx - mn)[1] / 2, (mx - mn)[2]]
    bb = p["bbox"]; p["size"] = [bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]]
    p["mass_g"] = p["vol_mm3"] * RHO / 1000.0
    p["mesh_data"] = mesh_views(v); p["global_bbox"] = [list(map(float, mn)), list(map(float, mx))]
    VIEWS[p["name"]] = p["mesh_data"]
    BYNAME[p["name"]] = p


def layout_mesh(S, part, da, fr, pads, iso_pad=40):
    c = layout(S, part, da, fr, pads, iso_pad)
    iv = c.V["iso"]
    d = part["mesh_data"]["iso"]
    tris = [[iv.P(*pt) for pt in t] for t in d["tris"]]
    base = np.array([0.45, 0.50, 0.55]) if S.T["name"] == "dark" else np.array([0.62, 0.66, 0.70])
    cols = [tuple(np.clip(base * (0.35 + 0.75 * s), 0, 1)) for s in d["shade"]]
    S.ax.add_collection(PolyCollection(tris, facecolors=cols, edgecolors=cols, linewidths=0.25, zorder=3))
    return c


def build_tray(S, part, da):
    k = S.k
    fr = {"top": (0.0, 0.42, 0.52, 1.0), "front": (0.0, 0.0, 0.52, 0.40), "right": (0.54, 0.0, 1.0, 0.40),
          "iso": (0.54, 0.42, 1.0, 1.0)}
    pads = {"top": (95, 120, 80, 85), "front": (95, 60, 70, 60), "right": (95, 60, 70, 60)}
    c = layout_mesh(S, part, da, fr, pads)
    T, F, R = c.V["top"], c.V["front"], c.V["right"]
    sx, sy, sz = part["size"]
    M = ["MESH"]
    c.hd("top", -sx / 2, sx / 2, -sy / 2, -sy / 2, T.B() - 40 * k, fmt(sx), M, "bbox X (mesh)", sx)
    c.vd("top", -sy / 2, sy / 2, sx / 2, sx / 2, T.R() + 40 * k, fmt(sy), M, "bbox Y (mesh)", sy)
    c.hd("front", -sx / 2, sx / 2, 0, 0, F.B() - 40 * k, fmt(sx), M, "bbox X (mesh)", sx)
    c.vd("front", 0, sz, sx / 2, sx / 2, F.R() + 40 * k, fmt(sz), M, "bbox Z (mesh)", sz)
    c.hd("right", -sy / 2, sy / 2, 0, 0, R.B() - 40 * k, fmt(sy), M, "bbox Y (mesh)", sy)
    c.vd("right", 0, sz, sy / 2, sy / 2, R.R() + 40 * k, fmt(sz), M, "bbox Z (mesh)", sz)
    # see-through apertures in the front view (interior rings of the silhouette): measured window size / pitch
    rings = [np.array(r) for r in part["mesh_data"]["front"]["vis"]]
    inner = sorted([(r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()) for r in rings
                    if (r[:, 0].max() - r[:, 0].min()) < sx * 0.5], key=lambda t: t[0])
    part["windows"] = [dict(x0=t[0], x1=t[1], z0=t[2], z1=t[3]) for t in inner]
    if inner:
        w0 = inner[0]; ww = w0[1] - w0[0]; wh = w0[3] - w0[2]
        c.hd("front", w0[0], w0[1], w0[3], w0[3], F.Tp() + 28 * k, fmt(ww, 1), M, "see-through window width (mesh, front view)", ww)
        c.vd("front", w0[2], w0[3], w0[0], w0[0], F.P(w0[0] - 3.5, 0)[0], fmt(wh, 1), M, "see-through window height (mesh, front view)", wh)
        if len(inner) > 1:
            pitch = (inner[1][0] + inner[1][1]) / 2 - (w0[0] + w0[1]) / 2
            c.hd("front", w0[0], inner[1][0], w0[3], w0[3], F.Tp() + 56 * k, fmt(pitch, 1), M, "window pitch (mesh, left edge to left edge)", pitch)
    gb = part["global_bbox"]
    c.feat("A", f"Bounding box {fmt(sx)} x {fmt(sy)} x {fmt(sz)} mm (measured)", M, "bbox", None, 1)
    c.feat("B", f"{len(inner)} see-through windows, " + (f"{fmt(inner[0][1]-inner[0][0],1)} x {fmt(inner[0][3]-inner[0][2],1)} each (front view)" if inner else ""), M, "windows", None, len(inner))
    c.feat("C", "Other detail (ribs, strap loops, bevels) NOT\ndimensioned: mesh only, no master CAD", M, "undimensioned details", None, 1)
    return c


def build_strut(S, part, da):
    k = S.k
    fr = {"top": (0.0, 0.62, 0.40, 1.0), "front": (0.0, 0.05, 0.40, 0.58), "right": (0.42, 0.05, 0.72, 0.95),
          "iso": (0.72, 0.30, 1.0, 1.0)}
    pads = {"top": (95, 100, 80, 80), "front": (95, 90, 70, 60), "right": (110, 110, 80, 80)}
    c = layout_mesh(S, part, da, fr, pads)
    T, F, R = c.V["top"], c.V["front"], c.V["right"]
    sx, sy, sz = part["size"]
    M = ["MESH"]
    c.hd("top", -sx / 2, sx / 2, -sy / 2, -sy / 2, T.B() - 40 * k, fmt(sx), M, "bbox X (mesh)", sx)
    c.vd("top", -sy / 2, sy / 2, sx / 2, sx / 2, T.R() + 40 * k, fmt(sy), M, "bbox Y (mesh)", sy)
    c.hd("front", -sx / 2, sx / 2, 0, 0, F.B() - 40 * k, fmt(sx), M, "bbox X (mesh)", sx)
    c.vd("front", 0, sz, sx / 2, sx / 2, F.R() + 40 * k, fmt(sz), M, "bbox Z (mesh)", sz)
    c.hd("right", -sy / 2, sy / 2, 0, 0, R.B() - 40 * k, fmt(sy), M, "bbox Y (mesh)", sy)
    c.vd("right", 0, sz, sy / 2, sy / 2, R.R() + 40 * k, fmt(sz), M, "bbox Z (mesh)", sz)
    # measured top / bottom face centres (flat faces at z = 0 and z = sz)
    v = mesh_local(f"{STL}/{part['stl']}")[0]
    flat_top = v[(np.abs(v[:, :, 2] - sz) < 0.05)] if False else None
    pts = v.reshape(-1, 3)
    yt = pts[np.abs(pts[:, 2] - sz) < 1e-3][:, 1]; yb = pts[np.abs(pts[:, 2]) < 1e-3][:, 1]
    ct = (yt.min() + yt.max()) / 2; cb = (yb.min() + yb.max()) / 2
    part["face_centre_offset"] = abs(ct - cb); part["flat_top_w"] = yt.max() - yt.min(); part["flat_bot_w"] = yb.max() - yb.min()
    c.hd("right", ct, cb, sz, 0, R.Tp() + 30 * k, fmt(abs(ct - cb)), M, "lean: Y offset between top- and bottom-face centres (mesh)", abs(ct - cb))
    c.feat("A", f"Bounding box {fmt(sx)} x {fmt(sy)} x {fmt(sz)} mm (measured)", M, "bbox", None, 1)
    c.feat("B", f"Leaning bar: Y offset top-to-bottom face centres\n{fmt(abs(ct - cb))} mm (measured); flat faces {fmt(part['flat_top_w'])} wide", M, "lean offset", abs(ct - cb), 1)
    c.feat("C", "No holes / fasteners are modelled in the mesh;\nthe 4 strut screws exist only in the Blender scene", M, "no hole data", None, 0)
    return c


BUILD = dict(BottomPlate=lambda S, p, da: build_plate(S, p, da, False), TopPlate=lambda S, p, da: build_plate(S, p, da, True),
             Hatch=build_hatch, Arm=build_arm, MotorCassette=build_cassette, Skid=build_skid,
             BatteryTray=build_tray, SkidStrut=build_strut)


def render(part, theme, W, H, sheet_no, n):
    S = Sheet(theme, W, H)
    fr = frame_area(S)
    c = BUILD[part["name"]](S, part, fr)
    frame(S, part, sheet_no, n, c, mesh=part.get("mesh", False))
    panel(S, part, c, mesh=part.get("mesh", False),
          extra_lines=(["Mesh dims are MEASURED from the Blender STL;\nno hole, fit or fastener data exists.\nThe FreeCAD master has no such part (R-14)."]
                       if part.get("mesh") else ["Hole sizes are clearance-hole ASSUMPTIONS\n(M3 = 3.4, M2 = 2.2); thread, fastener type\nand bolt length are not specified."]))
    return S, c


def frame_area(S):
    W, H = S.W, S.H
    hh = 0.058 * H; tb_h = 0.125 * H; y0 = 0.012 * H
    return (0.012 * W, y0 + tb_h + 0.012 * H, 0.742 * W, H - hh - 0.012 * H)


def main():
    allp = PARTS + MESHPARTS
    n = len(allp)
    os.makedirs(OUTDIR, exist_ok=True)
    manifest = dict(generated="2026-12-20", source="PDR/supporting/mechanical/freecad_B_dump.json (FreeCAD master PPDrone_Concept_B_Master.FCStd) and STL meshes",
                    units="mm", material="PLA (assumed)", density_g_cm3=RHO,
                    mass_note="mass = BRep/mesh volume x 1.24 g/cm3; 100 % infill upper bound, not slicer output",
                    disclaimer=DISC, colour_rule="cyan = SPEC/derived/design; amber = depends on a PLACEHOLDER/CANDIDATE/ASSUMPTION Params flag, or measured from concept mesh",
                    sheets=[])
    pdf = PdfPages(f"{ROOT}/PDR/PP_Drone_B_Part_Drawings.pdf")
    for i, p in enumerate(allp, 1):
        S, c = render(p, DARK, 1920, 1080, i, n)
        png = f"{OUTDIR}/{p['name']}_sheet.png"
        S.fig.savefig(png, dpi=100, facecolor=DARK["bg"]); plt.close(S.fig)
        S2, c2 = render(p, LIGHT, 1654, 1169, i, n)
        pdf.savefig(S2.fig, facecolor="white"); plt.close(S2.fig)
        manifest["sheets"].append(dict(
            sheet=i, part_id=p["id"], part=p["name"], title=p["title"], qty=p["qty"], png=f"PDR/mechanical/drawings/{p['name']}_sheet.png",
            source=("concept mesh " + p["stl"] + " (not in master CAD)") if p.get("mesh") else "FreeCAD master body " + p["dump"],
            confidence="lower (mesh-measured)" if p.get("mesh") else "master CAD (concept geometry, not released)",
            bbox_size_mm=[round(x, 3) for x in p["size"]], bbox_mm=[round(x, 4) for x in p["bbox"]],
            volume_mm3=round(p["vol_mm3"], 2), mass_bound_g=round(p["mass_g"], 3), mass_bound_total_g=round(p["mass_g"] * p["qty"], 3),
            feature_schedule=[dict(letter=chr(65 + j), text=f["text"].replace("\n", " "), color=f["color"], depends_on=f["deps"]) for j, f in enumerate(c.sched)],
            dimensions=c.rows))
        print("sheet", i, p["id"], p["name"], "dims", len(c.rows))
    pdf.close()
    json.dump(manifest, open(f"{OUTDIR}/manifest.json", "w"), indent=1)


if __name__ == "__main__":
    main()
