"""Cards for the envelope-model renders (motor, prop, AIO placeholder, battery). Run with pdrenv python -I.
Each card is labelled ILLUSTRATIVE RENDER (envelope from published dimensions)."""
import os, json
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
BASE = os.path.join(ROOT, "PDR", "renders", "integration", "_base"); OUT = os.path.join(ROOT, "PDR", "figures", "components")
BG = (13, 15, 18); TXT = (230, 232, 235); MUT = (139, 145, 153); AMB = (242, 169, 59); CY = (63, 208, 224); GR = (76, 195, 138)
def F(sz, b=False): return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", sz, index=1 if b else 0)
C = [
 ("motor", "env_motor", AMB, "MOT-01  iFlight XING2 1404 3000KV", "Envelope: cylinder dia 19.9 x 18.4 mm + shaft dia 1.5 mm, 4 mm protrusion",
  ["Published and drawn: body dia 19.9 x 18.4 mm; shaft dia 1.5 mm; 4 mm protrusion.", "Not drawn (unpublished or not needed): bell shape, mounting-base outline, wires, the 4x M2 hole positions on the motor base (pitch 9 x 9 mm published)."]),
 ("prop", "env_prop", AMB, "PRP-01  Gemfan Hurricane 3016 tri-blade", "Envelope: swept disc dia 76.49 mm (1 mm thick, per FreeCAD master) + hub 5.5 mm tall",
  ["Published and drawn: disc dia 76.49 mm; hub thickness 5.5 mm; bore 1.5 mm.", "ILLUSTRATIVE: hub diameter (9 mm) and disc thickness (1 mm) are NOT published. Blade shape not drawn (max chord 8.84 mm published)."]),
 ("aio_fc_placeholder", "env_aio", CY, "AIO-01  BETAFPV F4 2-3S 20A AIO FC", "PLACEHOLDER 32 x 32 mm board (amber) + published 26 x 26 mm mount pattern (cyan marks)",
  ["Published and drawn: 26 x 26 mm mount pattern only (mark positions at +/-13 mm).", "PLACEHOLDER: the 32 x 32 x 1 mm board is NOT the real outline (the real board is non-square with a power tab; outline, hole dia and height are not published). Marker size is not a hole diameter."]),
 ("battery", "env_battery", GR, "BAT-01  RDQ 3S 650 mAh 80C LiPo, XT30", "Envelope: box 64 x 28 x 20 mm (seller dimensions), edges bevelled for appearance",
  ["Published and drawn: 64 x 28 x 20 mm (L x W x H, seller data).", "Not drawn: XT30 lead, balance lead (type not stated), shrink wrap, corner radii. Delivered pack to be measured."]),
]
def wrap(d, t, f, w):
    out = []; l = ""
    for wd in t.split():
        x = (l + " " + wd).strip()
        if d.textlength(x, font=f) <= w: l = x
        else: out.append(l); l = wd
    return out + ([l] if l else [])
res = []
for cid, view, col, name, env, notes in C:
    im = Image.open(os.path.join(BASE, view + ".png")).convert("RGB")
    card = Image.new("RGB", (1600, 900), BG); d = ImageDraw.Draw(card)
    im = im.resize((820, 820), Image.LANCZOS); card.paste(im, (40, 40)); d.rounded_rectangle((40, 40, 860, 860), 18, outline=col, width=3)
    d.rounded_rectangle((60, 60, 640, 100), 8, fill=(10, 12, 15)); d.text((72, 66), "ILLUSTRATIVE RENDER (envelope from published dimensions)", font=F(18, True), fill=AMB)
    x = 900; y = 56
    for ln in wrap(d, name, F(38, True), 680): d.text((x, y), ln, font=F(38, True), fill=TXT); y += 48
    y += 14
    for ln in wrap(d, env, F(24), 680): d.text((x, y), ln, font=F(24), fill=col); y += 33
    y += 22
    for n in notes:
        for k, ln in enumerate(wrap(d, n, F(23), 670)): d.text((x + (0 if k == 0 else 22), y), ("- " if k == 0 else "") + ln, font=F(23), fill=TXT); y += 31
        y += 10
    for k, ln in enumerate(wrap(d, "Generated in Blender from component_data.json values (PDR/scripts/integration/build_integration.py). Not a photograph and not a manufacturer drawing; do not scale proportions beyond the listed dimensions.", F(17), 690)):
        d.text((x, 780 + k * 24), ln, font=F(17), fill=MUT)
    outp = os.path.join(OUT, f"{cid}_envelope.png"); card.save(outp); res.append(os.path.relpath(outp, ROOT))
print(res)
