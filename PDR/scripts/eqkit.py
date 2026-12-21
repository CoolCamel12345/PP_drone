"""Render LaTeX-style equations (matplotlib mathtext, no TeX install needed) to transparent PNGs."""
import os, hashlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
rcParams["mathtext.fontset"] = "stix"
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "figures", "equations"))
os.makedirs(OUT, exist_ok=True)

def eq(tex, color="#e6e8eb", size=22, bg="#14171c"):
    h = hashlib.md5((tex + color + bg + str(size)).encode()).hexdigest()[:10]
    p = os.path.join(OUT, f"eq_{h}.png")
    if not os.path.exists(p):
        fig = plt.figure(figsize=(0.1, 0.1), facecolor=bg)
        fig.text(0, 0, f"${tex}$", color=color, fontsize=size)
        fig.savefig(p, dpi=300, facecolor=bg, bbox_inches="tight", pad_inches=0.04)
        plt.close(fig)
    return p
