"""Shared dark-theme drawing helpers for PDR diagrams (matplotlib). Canvas 160 x 90 units, y downward."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

BG = "#0d0f12"; PANEL = "#14171c"; PANEL2 = "#191d23"; LINE = "#2a2f36"
TXT = "#e6e8eb"; MUTED = "#8b9199"
CYAN = "#3fd0e0"; AMBER = "#f2a93b"; GREEN = "#4cc38a"; RED = "#e5534b"; GREY = "#6b7280"

plt.rcParams["font.family"] = ["Arial", "Helvetica", "DejaVu Sans"]


def canvas(w=160, h=90):
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, fc=BG, ec="none", zorder=0))
    return fig, ax


def box(ax, x, y, w, h, title="", sub=None, ec=LINE, fc=PANEL, tc=TXT, lw=1.4, ls="-",
        fs=15, sfs=12, align="left", tag=None, tagc=None, z=2, r=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
    if align == "left":
        tx, ha = x + 1.8, "left"
    else:
        tx, ha = x + w / 2, "center"
    if title:
        ax.text(tx, y + 2.6, title, color=tc, fontsize=fs, fontweight="bold", ha=ha, va="top", zorder=z + 1)
    if sub:
        ty = y + (2.4 + (title.count("\n") + 1) * fs * 0.19 + 1.0 if title else 2.6)
        ax.text(tx, ty, sub, color=MUTED, fontsize=sfs, ha=ha, va="top", zorder=z + 1, linespacing=1.35)
    if tag:
        chip(ax, x + w - 1.2, y + 1.2, tag, tagc or MUTED, ha="right")


def chip(ax, x, y, text, color, ha="left", fs=9.5, z=6):
    ax.text(x, y, text, color=BG, fontsize=fs, fontweight="bold", ha=ha, va="top", zorder=z,
            bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.5", fc=color, ec="none"))


def container(ax, x, y, w, h, label, ec=LINE, ls="--", lc=MUTED):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.6",
                                fc="none", ec=ec, lw=1.2, ls=ls, zorder=1))
    ax.text(x + 2, y - 0.8, label, color=lc, fontsize=12, fontweight="bold", ha="left", va="bottom", zorder=3,
            bbox=dict(fc=BG, ec="none", pad=1.5))


def arrow(ax, pts, color=CYAN, lw=2.0, ls="-", head=True, label=None, lpos=0.5, loff=(0, -1.6), fs=11,
          lc=None, z=4, ha="center"):
    """pts: list of (x,y); polyline with arrow head on the last segment."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="round")
    p0, p1 = pts[-2], pts[-1]
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>" if head else "-", mutation_scale=14,
                                 color=color, lw=lw, ls=ls, zorder=z, shrinkA=0, shrinkB=0))
    if label:
        # label on segment containing lpos fraction of total length
        import math
        segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
        target = lpos * sum(L); acc = 0
        for (a, b), l in zip(segs, L):
            if acc + l >= target:
                t = (target - acc) / l if l else 0
                mx, my = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                break
            acc += l
        ax.text(mx + loff[0], my + loff[1], label, color=lc or color, fontsize=fs, ha=ha, va="center", zorder=z + 1,
                bbox=dict(fc=BG, ec="none", pad=1.0))


def legend(ax, items, x=4, y=86.5, gap=0):
    cx = x
    for color, ls, text in items:
        ax.plot([cx, cx + 5], [y, y], color=color, lw=2.4, ls=ls, zorder=5)
        t = ax.text(cx + 6.2, y, text, color=MUTED, fontsize=11, va="center", zorder=5)
        cx += 6.2 + len(text) * 0.95 + 5 + gap


def footer(ax, text, y=89):
    ax.text(80, y, text, color=MUTED, fontsize=9, ha="center", va="bottom", zorder=5)


def save(fig, path):
    fig.savefig(path, dpi=120, facecolor=BG)
    plt.close(fig)
