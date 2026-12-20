"""Builds presentation sheets from the Blender renders: per-concept contact sheet (5 views) and a 2x2 overview."""
import os, glob
from PIL import Image, ImageDraw, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "renders"))
NAMES = {"A": "COMPACT TACTICAL", "B": "MODULAR INDUSTRIAL", "C": "AEROSPACE MINIMALIST", "D": "PROTECTIVE / ROBUST"}
VIEWS = ["01_perspective", "02_top", "03_side", "04_exploded", "05_detail"]
def font(sz):
    for f in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
def sheet(tag):
    ims = [Image.open(f"{R}/concept_{tag}/concept_{tag}_{v}.png").convert("RGB") for v in VIEWS]
    w, h = 960, 540
    ims = [i.resize((w, h), Image.LANCZOS) for i in ims]
    W, H = w * 3, h * 2 + 90
    S = Image.new("RGB", (W, H), (6, 7, 9))
    d = ImageDraw.Draw(S)
    d.text((30, 22), f"PP DRONE  |  CONCEPT {tag} - {NAMES[tag]}", fill=(215, 220, 226), font=font(34))
    d.text((W - 760, 34), "PRELIMINARY CONCEPT - NOT STRUCTURALLY VALIDATED", fill=(150, 156, 164), font=font(20))
    pos = [(0, 90), (w, 90), (2 * w, 90), (0, 90 + h), (w, 90 + h)]
    for im, p in zip(ims, pos):
        S.paste(im, p)
    d.text((2 * w + 40, 90 + h + 40), "Views: 3/4 perspective, top,\nside, exploded, detail.\nGeometry: Blender (visual) +\nFreeCAD (parametric).\nHardware dimensions are\ncandidate placeholders.", fill=(150, 156, 164), font=font(22))
    S.save(f"{R}/concept_{tag}/concept_{tag}_contact_sheet.jpg", quality=92)
def overview():
    w, h = 960, 540
    S = Image.new("RGB", (w * 2, h * 2 + 80), (6, 7, 9))
    d = ImageDraw.Draw(S)
    d.text((30, 20), "PP DRONE  |  FOUR MECHANICAL CONCEPTS (PRELIMINARY)", fill=(215, 220, 226), font=font(32))
    for i, t in enumerate("ABCD"):
        im = Image.open(f"{R}/concept_{t}/concept_{t}_01_perspective.png").convert("RGB").resize((w, h), Image.LANCZOS)
        S.paste(im, ((i % 2) * w, 80 + (i // 2) * h))
    S.save(f"{R}/overview_four_concepts.jpg", quality=92)
if __name__ == "__main__":
    for t in "ABCD":
        sheet(t)
    overview()
    print("sheets ok")
