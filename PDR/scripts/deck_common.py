import os
from deckkit import *

HERE = os.path.dirname(os.path.abspath(__file__))
PDR = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PDR, ".."))
DIA = os.path.join(PDR, "figures", "diagrams")
SIM = os.path.join(PDR, "figures", "sim")
REN = os.path.join(PDR, "renders")
MECH = os.path.join(ROOT, "Mechanical")

BASIS = {
    "sim": ("SIMULATION ONLY", AMBER),
    "concept": ("CONCEPT GEOMETRY", AMBER),
    "mfr": ("MANUFACTURER DATA + ESTIMATES", AMBER),
    "est": ("DERIVED ESTIMATE", AMBER),
    "prop": ("PROPOSED", AMBER),
    "ver": ("VERIFIED IN REPO", GREEN),
    "mix": ("MIXED: SEE LABELS", AMBER),
    "open": ("OPEN / NOT STARTED", RED),
}
CM = 0.5  # left/right margin


def std(deck, section, title, basis=None, notes=""):
    s = deck.slide()
    s.notes = notes
    s.text(CM, 0.27, 8.5, 0.2, section.upper(), size=9.5, color=CYAN, bold=True)
    if basis:
        lab, col = BASIS[basis]
        w = sw(lab, 8.5, True) / 72.0 + 0.16
        s.chip(W - CM - w, 0.25, lab, col)
    s.text(CM, 0.5, W - 2 * CM, 0.55, title, size=23, color=WHITE, bold=True)
    s.line(CM, 1.12, W - CM, 1.12, LINE, 0.75)
    s.text(CM, 7.14, 10, 0.2, "PP DRONE  |  PRELIMINARY DESIGN REVIEW  |  Educational prototype. Not airworthy. No flight approval requested.", size=7.5, color=MUTED)
    s.text(W - CM - 1.0, 7.14, 1.0, 0.2, str(len(deck.slides)), size=8, color=MUTED, align="r")
    return s


def panel(s, x, y, w, h, title=None, fill=PANEL, line=LINE, tcolor=CYAN):
    s.rect(x, y, w, h, fill=fill, line=line, lw=0.75, r=0.06)
    if title:
        s.text(x + 0.14, y + 0.1, w - 0.28, 0.2, title.upper(), size=8.5, color=tcolor, bold=True)


def bullets(s, x, y, w, h, items, size=11.5, color=TXT, after=4):
    paras = []
    for it in items:
        if isinstance(it, str):
            paras.append(dict(text=it, bullet="\u2022", after=after, size=size, color=color))
        else:
            d = dict(it); d.setdefault("bullet", "\u2022"); d.setdefault("after", after); d.setdefault("size", size)
            paras.append(d)
    return s.text(x, y, w, h, paras, size=size, color=color)


def diagram_slide(deck, section, title, img, points, basis, notes="", head="Reading the diagram", psize=10.5):
    s = std(deck, section, title, basis, notes)
    s.image(img, CM, 1.28, 9.85, 5.7, fit="contain")
    panel(s, 10.55, 1.3, 2.28, 5.6, head)
    bullets(s, 10.69, 1.62, 2.02, 5.2, points, size=psize, after=6)
    return s


def status_color(t):
    t = t.upper()
    if t.startswith(("VERIFIED", "SELECTED", "READY", "DONE", "PASS", "OK")):
        return GREEN
    if t.startswith(("NOT", "OPEN", "UNRESOLVED", "UNVERIFIED", "NO ")):
        return RED
    return AMBER


def cell(text, color=None, bold=False, fill=None):
    d = dict(text=text)
    if color: d["color"] = color
    if bold: d["bold"] = True
    if fill: d["fill"] = fill
    return d


def mark(deck, s, key):
    """Register slide s under a key so text can say {#key} and be resolved to its final number."""
    if not hasattr(deck, "keys"):
        deck.keys = {}
    deck.keys[key] = deck.slides.index(s) + 1
    return s


def earlier(s, label="EARLIER FREECAD MASTER (SUPERSEDED)"):
    s.chip(5.9, 0.25, label, AMBER)
    return s
