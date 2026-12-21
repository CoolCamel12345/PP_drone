"""Drawing-sheet primitives (matplotlib, pixel coordinates, y up). One code path renders the dark 1920x1080
PNG and the white A3 landscape PDF page. Dimension colour: cyan = SPEC/derived/design, amber = depends on a
PLACEHOLDER / CANDIDATE / ASSUMPTION parameter (see the 'status / comment' column of the FreeCAD Params sheet)."""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle, FancyBboxPatch
from matplotlib.collections import LineCollection, PolyCollection

plt.rcParams["font.family"] = ["Arial", "Helvetica", "DejaVu Sans"]
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["pdf.fonttype"] = 42

DARK = dict(name="dark", bg="#0d0f12", panel="#14171c", panel2="#191d23", line="#e6e8eb", muted="#8b9199",
            cyan="#3fd0e0", amber="#f2a93b", green="#4cc38a", red="#e5534b", grid="#2a2f36", hid="#6b7280",
            fill="#1b1f26", fs=11.5, lw=1.0)
LIGHT = dict(name="light", bg="#ffffff", panel="#f4f5f7", panel2="#eceef1", line="#111418", muted="#555b63",
             cyan="#0a7e8c", amber="#b85f00", green="#1b7f55", red="#b3261e", grid="#9aa0a8", hid="#8b9199",
             fill="#f3f6f8", fs=8.6, lw=0.8)


def fmt(x, nd=2):
    s = f"{x:.{nd}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Sheet:
    def __init__(self, theme, W, H):
        self.T = theme; self.W = W; self.H = H
        self.fig = plt.figure(figsize=(W / 100.0, H / 100.0), dpi=100, facecolor=theme["bg"])
        self.ax = self.fig.add_axes([0, 0, 1, 1]); self.ax.set_xlim(0, W); self.ax.set_ylim(0, H); self.ax.axis("off")
        self.ax.add_patch(Rectangle((0, 0), W, H, fc=theme["bg"], ec="none", zorder=0))
        self.k = W / 1920.0 if theme["name"] == "dark" else W / 1654.0   # px-per-design-px
        self.fs = theme["fs"]
        self._r = self.fig.canvas.get_renderer()

    # ---- text -----------------------------------------------------------------
    def col(self, c):
        return self.T.get(c, c)

    def text(self, x, y, s, c="line", size=None, ha="left", va="center", weight="normal", z=8, bg=None, rot=0,
             italic=False, ls=1.25, mono=False):
        size = size or self.fs
        t = self.ax.text(x, y, s, color=self.col(c), fontsize=size, ha=ha, va=va, fontweight=weight, zorder=z,
                         rotation=rot, linespacing=ls, fontstyle="italic" if italic else "normal",
                         family="monospace" if mono else None,
                         bbox=dict(fc=self.col(bg), ec="none", pad=1.2) if bg else None)
        return t

    def tw(self, s, size=None, weight="normal"):
        """text width in px"""
        t = self.ax.text(0, 0, s, fontsize=size or self.fs, fontweight=weight)
        w = t.get_window_extent(self._r).width; t.remove(); return w

    def line(self, p, q, c="line", lw=None, ls="-", z=5, alpha=1.0):
        self.ax.plot([p[0], q[0]], [p[1], q[1]], color=self.col(c), lw=(lw or self.T["lw"]), ls=ls, zorder=z,
                     alpha=alpha, solid_capstyle="butt")

    def rect(self, x, y, w, h, fc="panel", ec="grid", lw=0.8, z=1, r=0):
        if r:
            self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                             fc=self.col(fc), ec=self.col(ec), lw=lw, zorder=z))
        else:
            self.ax.add_patch(Rectangle((x, y), w, h, fc=self.col(fc), ec=self.col(ec), lw=lw, zorder=z))

    def chip(self, x, y, s, c="green", size=None, ha="left", tc=None):
        self.text(x, y, s, c=tc or "bg", size=size or self.fs * 0.85, ha=ha, weight="bold", z=9,
                  bg=c)

    def arrow(self, tip, frm, c, size=7):
        self.ax.annotate("", xy=tip, xytext=frm, zorder=7,
                         arrowprops=dict(arrowstyle=f"-|>,head_length={0.34*size/7:.2f},head_width={0.13*size/7:.2f}",
                                         color=self.col(c), lw=0.9 * self.T["lw"], shrinkA=0, shrinkB=0))

    def save_png(self, path):
        self.fig.savefig(path, dpi=100, facecolor=self.T["bg"])
        plt.close(self.fig)


class View:
    """Orthographic/iso view: polylines in mm (view frame), mapped to px with uniform scale s."""

    def __init__(self, S, data, cell, s, name="", hid=True, centre=True, pad=(0, 0, 0, 0)):
        self.S = S; self.d = data; self.s = s; self.name = name
        pts = [p for l in data["vis"] for p in l] or [(0, 0)]
        a = np.array(pts)
        self.x0, self.y0 = a.min(0); self.x1, self.y1 = a.max(0)
        cx0, cy0, cx1, cy1 = cell
        # centre the geometry (plus asymmetric dim padding l,r,b,t in px) inside the cell
        l, r, b, t = pad
        gw = (self.x1 - self.x0) * s; gh = (self.y1 - self.y0) * s
        self.ox = cx0 + (cx1 - cx0 - gw - l - r) / 2 + l - self.x0 * s
        self.oy = cy0 + (cy1 - cy0 - gh - b - t) / 2 + b - self.y0 * s
        self.hid = hid; self.pad = pad

    def P(self, x, y):
        return (self.ox + x * self.s, self.oy + y * self.s)

    def L(self):
        return self.ox + self.x0 * self.s

    def R(self):
        return self.ox + self.x1 * self.s

    def B(self):
        return self.oy + self.y0 * self.s

    def Tp(self):
        return self.oy + self.y1 * self.s

    def draw(self, iso=False):
        S = self.S; T = S.T
        if self.hid and not iso:
            segs = [[self.P(*p) for p in l] for l in self.d["hid"]]
            if segs:
                S.ax.add_collection(LineCollection(segs, colors=S.col("hid"), linewidths=0.55 * T["lw"],
                                                   linestyles=(0, (3.2, 2.4)), zorder=3, alpha=0.8))
        segs = [[self.P(*p) for p in l] for l in self.d["vis"]]
        S.ax.add_collection(LineCollection(segs, colors=S.col("line"), linewidths=1.15 * T["lw"], zorder=4,
                                           capstyle="round", joinstyle="round"))

    def centreline(self, p, q, ext=10):
        S = self.S
        a = np.array(self.P(*p)); b = np.array(self.P(*q)); u = (b - a) / (np.linalg.norm(b - a) or 1)
        S.line(a - u * ext, b + u * ext, c="muted", lw=0.5 * S.T["lw"], ls=(0, (9, 2, 1.5, 2)), z=2)

    # ---- dimensions ---------------------------------------------------------
    def _dimtext(self, mid, ang, text, col, off=None, rot=True):
        S = self.S
        S.text(mid[0], mid[1], text, c=col, size=S.fs, ha="center", va="center", rot=ang if rot else 0,
               bg="bg", z=9)

    def hdim(self, x1, x2, y1, y2, at, text, col, ext_gap=3, outside=None):
        """horizontal dim between feature points (x1,y1),(x2,y2) with dimension line at absolute px y=at"""
        S = self.S; k = S.k
        a = self.P(x1, y1); b = self.P(x2, y2)
        xa, xb = a[0], b[0]
        sgn = 1 if at > a[1] else -1
        for (px, py) in ((a[0], a[1]), (b[0], b[1])):
            S.line((px, py + sgn * ext_gap * k), (px, at + sgn * 5 * k), c=col, lw=0.6 * S.T["lw"], z=6)
        self._dim_line(xa, xb, at, at, text, col, horizontal=True, outside=outside)

    def vdim(self, y1, y2, x1, x2, at, text, col, ext_gap=3, outside=None):
        S = self.S; k = S.k
        a = self.P(x1, y1); b = self.P(x2, y2)
        sgn = 1 if at > a[0] else -1
        for (px, py) in ((a[0], a[1]), (b[0], b[1])):
            S.line((px + sgn * ext_gap * k, py), (at + sgn * 5 * k, py), c=col, lw=0.6 * S.T["lw"], z=6)
        self._dim_line(a[1], b[1], at, at, text, col, horizontal=False, outside=outside)

    def _dim_line(self, p, q, a_, b_, text, col, horizontal, outside=None):
        S = self.S; k = S.k
        lo, hi = min(p, q), max(p, q)
        tw = S.tw(text) + 8 * k
        fits = (hi - lo) > tw + 24 * k if outside is None else not outside
        if horizontal:
            y = a_
            if fits:
                S.arrow((lo, y), (lo + 14 * k, y), col); S.arrow((hi, y), (hi - 14 * k, y), col)
                S.line((lo, y), (hi, y), c=col, lw=0.7 * S.T["lw"], z=6)
                S.text((lo + hi) / 2, y + S.fs * 0.85, text, c=col, ha="center", z=9)
            else:
                S.arrow((lo, y), (lo - 14 * k, y), col); S.arrow((hi, y), (hi + 14 * k, y), col)
                S.line((lo - 14 * k, y), (hi + 14 * k, y), c=col, lw=0.7 * S.T["lw"], z=6)
                S.text(hi + 18 * k, y, text, c=col, ha="left", z=9)
        else:
            x = a_
            if fits:
                S.arrow((x, lo), (x, lo + 14 * k), col); S.arrow((x, hi), (x, hi - 14 * k), col)
                S.line((x, lo), (x, hi), c=col, lw=0.7 * S.T["lw"], z=6)
                S.text(x - S.fs * 0.55, (lo + hi) / 2, text, c=col, ha="center", rot=90, z=9)
            else:
                S.arrow((x, lo), (x, lo - 14 * k), col); S.arrow((x, hi), (x, hi + 14 * k), col)
                S.line((x, lo - 14 * k), (x, hi + 14 * k), c=col, lw=0.7 * S.T["lw"], z=6)
                S.text(x - S.fs * 0.55, hi + 18 * k, text, c=col, ha="center", va="bottom", rot=90, z=9)

    def adim(self, p1, p2, off, text, col, ext_gap=3):
        """aligned dimension between mm points p1,p2; off px perpendicular (left of p1->p2 is +)"""
        S = self.S; k = S.k
        a = np.array(self.P(*p1)); b = np.array(self.P(*p2))
        u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]])
        a2 = a + n * off * k; b2 = b + n * off * k
        sg = 1 if off > 0 else -1
        for s0, s1 in ((a, a2), (b, b2)):
            S.line(s0 + n * ext_gap * k * sg, s1 + n * 5 * k * sg, c=col, lw=0.6 * S.T["lw"], z=6)
        S.arrow(tuple(a2), tuple(a2 + u * 14 * k), col); S.arrow(tuple(b2), tuple(b2 - u * 14 * k), col)
        S.line(a2, b2, c=col, lw=0.7 * S.T["lw"], z=6)
        mid = (a2 + b2) / 2
        ang = math.degrees(math.atan2(u[1], u[0]))
        if ang > 90 or ang < -90: ang += 180
        S.text(mid[0] + n[0] * S.fs * 0.85 * sg, mid[1] + n[1] * S.fs * 0.85 * sg, text, c=col, ha="center", rot=ang, z=9)

    def leader(self, xy, to, text, col, ha="left", dot=True, va="center"):
        """leader from mm point xy to absolute px point 'to', text at 'to'"""
        S = self.S; k = S.k
        a = self.P(*xy)
        S.line(a, to, c=col, lw=0.7 * S.T["lw"], z=6)
        if dot:
            S.ax.plot([a[0]], [a[1]], "o", ms=2.6 * k * 1.0, color=S.col(col), zorder=7)
        # short shelf
        sh = 8 * k * (1 if ha == "left" else -1)
        S.line(to, (to[0] + sh, to[1]), c=col, lw=0.7 * S.T["lw"], z=6)
        S.text(to[0] + sh + (3 * k if ha == "left" else -3 * k), to[1], text, c=col, ha=ha, va=va, z=9)


def poly_shaded(S, tris_px, shade, face_rgb):
    pc = PolyCollection(tris_px, facecolors=shade, edgecolors=shade, linewidths=0.3, zorder=3)
    S.ax.add_collection(pc)
