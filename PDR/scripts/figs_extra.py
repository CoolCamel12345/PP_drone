import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dlib import *
import matplotlib.pyplot as plt
import numpy as np
import bom_data as B
from risk_data import RISKS
HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "..", "figures", "diagrams")

# ---- budget chart
bd = B.budget()
fig = plt.figure(figsize=(16, 7.2), dpi=120, facecolor=BG)
ax = fig.add_axes([0.20, 0.16, 0.74, 0.70], facecolor=PANEL)
rows = [("Low case\n(BOM.md as written\n+ published AIO shipping)", [(255.88, CYAN, "BOM.md $255.88"), (5.0, AMBER, "")]),
        ("Expected\n(itemised must-haves\n+ estimated shipping)", [(bd["core"], CYAN, f"Core ${bd['core']:.2f}"), (bd["must"], GREEN, f"HW ${bd['must']:.0f}"), (bd["shipping"], AMBER, f"Ship ${bd['shipping']:.0f}")]),
        ("Planning\n(expected + 10%\ncontingency)", [(bd["core"], CYAN, ""), (bd["must"], GREEN, ""), (bd["shipping"], AMBER, ""), (bd["contingency"], RED, f"+10%")])]
for i, (lab, segs) in enumerate(rows):
    left = 0
    for v, c, t in segs:
        ax.barh(i, v, left=left, color=c, height=0.5, edgecolor=BG)
        if t and v > 20:
            ax.text(left + v / 2, i, t, ha="center", va="center", color=BG, fontsize=12, fontweight="bold")
        left += v
    ax.text(left + 4, i, f"${left:.0f}", va="center", color=TXT, fontsize=17, fontweight="bold")
ax.axvline(300, color=RED, lw=2, ls="--"); ax.text(301.5, -0.62, "$300 target\n(CST-001, incl. shipping + tax)", color=RED, fontsize=12, va="top")
ax.set_yticks(range(3)); ax.set_yticklabels([r[0] for r in rows], color=TXT, fontsize=12); ax.invert_yaxis()
ax.set_xlim(0, 420); ax.set_ylim(2.7, -0.7)
ax.tick_params(colors=MUTED); ax.set_xlabel("USD, before sales tax", color=MUTED, fontsize=12)
for s in ax.spines.values(): s.set_color(LINE)
ax.grid(axis="x", color=LINE, lw=0.8); ax.set_axisbelow(True)
fig.text(0.02, 0.93, "Delivered cost vs the $300 target", color=TXT, fontsize=18, fontweight="bold")
fig.text(0.02, 0.885, "Prices displayed by retailers on 2026-12-20; only BETAFPV shipping is a published rate. Tax is not estimated.", color=MUTED, fontsize=12)
fig.savefig(os.path.join(FIG, "10_budget.png"), dpi=120, facecolor=BG); plt.close(fig)

# ---- risk heat map
fig = plt.figure(figsize=(9, 7.4), dpi=120, facecolor=BG)
ax = fig.add_axes([0.11, 0.12, 0.86, 0.80], facecolor=BG)
for L in range(1, 6):
    for S in range(1, 6):
        sc = S * L
        col = "#5c2323" if sc >= 15 else ("#5c4a1d" if sc >= 8 else "#1d4a37")
        ax.add_patch(plt.Rectangle((L - 0.5, S - 0.5), 1, 1, fc=col, ec=BG, lw=3))
cells = {}
for r in RISKS:
    cells.setdefault((r[3], r[2]), []).append(r[0].replace("R-", ""))
for (L, S), ids in cells.items():
    txt = "\n".join([", ".join(ids[i:i + 3]) for i in range(0, len(ids), 3)])
    ax.text(L, S, txt, ha="center", va="center", color=TXT, fontsize=13, fontweight="bold")
ax.set_xlim(0.5, 5.5); ax.set_ylim(0.5, 5.5)
ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6))
ax.set_xticklabels(["1\nrare", "2", "3\npossible", "4", "5\nexpected"], color=MUTED, fontsize=11)
ax.set_yticklabels(["1\nminor", "2", "3\nmajor", "4", "5\ncritical"], color=MUTED, fontsize=11)
ax.set_xlabel("Likelihood (judgement)", color=MUTED, fontsize=12); ax.set_ylabel("Severity (judgement)", color=MUTED, fontsize=12)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
fig.text(0.02, 0.96, "Risk map (numbers are risk IDs, R-nn)", color=TXT, fontsize=14, fontweight="bold")
fig.savefig(os.path.join(FIG, "11_risk_heatmap.png"), dpi=120, facecolor=BG); plt.close(fig)
print("ok")
