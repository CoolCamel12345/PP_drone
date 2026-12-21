"""PIL annotation of the integration renders: numbered callouts (anchor projected from 3D), mating-part lines, colour key, caveats.
Run with pdrenv python: pdrenv/bin/python -I annotate_integration.py   (reads renders/integration/_base, writes renders/integration/*.png + manifest.json)"""
import os, json, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RD = os.path.join(ROOT, "PDR", "renders", "integration"); BD = os.path.join(RD, "_base")
S = 2
TXT = (236, 238, 241); MUT = (150, 156, 164); AM = (242, 169, 59); CY = (63, 208, 224); GR = (76, 195, 138); RED = (229, 83, 75)
def F(sz, bold=False):
    return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", sz * S, index=1 if bold else 0)
T = {
 "01_motor_prop_cassette": ("Motor + propeller seated on cassette C1 on arm A1 (front-left corner)", "Printed: A1 arm, C1 cassette (grey; plates ghosted). Purchased: motor and prop envelopes (amber). Arm root toward the left."),
 "01b_motor_lift_m2_pattern": ("Motor lifted 20 mm: the M2 9 x 9 mm pattern on the cassette boss", "Lines join each motor mounting position to the matching C1 hole. Cassette-boss notch at each hole is a finding (0.464 mm)."),
 "02_fc_stack_hatch": ("AIO flight-controller placeholder on the top-plate posts, hatch H1 ghosted over it", "FC outline and height are NOT published: the cyan block is a 32 x 32 x 8 mm placeholder (amber edges). Cyan discs mark the published 26 x 26 pattern."),
 "03_battery_bay": ("Battery pack in the bay between the plates; strap slots visible (plates ghosted)", "Arms hidden for clarity (their clamp posts pass through the bay outside the pack footprint). No strap route or lead exit is designed."),
 "04_full_assembly": ("Full assembly: purchased components visible, printed parts ghosted", "Props shown as swept-disc envelopes (blade shape unpublished); hub diameter illustrative. Battery and FC lie inside the plate stack."),
 "05_exploded_purchased_to_printed": ("Exploded view: each purchased component above the printed part it mates with", "Dashed lines join mating features. Explosion offsets are illustrative only (not assembly instructions)."),
 "06_skid_interface": ("Skid S1 bolted beneath bottom plate P1", "Skid bolt pattern (x = +/-14 mm) matches P1 holes at (+/-14, +/-27 mm); printed-to-printed interface (no purchased component). S1 lowered 22 mm and viewed from below; dashed lines join each bolt axis to P1."),
 "07_hatch_lug_interface": ("Hatch H1 lug and top-plate P2 hole (hatch lifted 16 mm)", "M3 clearance holes dia 3.4 mm at y = +/-24 mm in both parts; retention fastener (thread or insert) not designed. Printed-to-printed."),
}
KEY = [((200, 205, 212), "printed part (PLA, FreeCAD master); translucent = ghosted"), (CY, "electronics (AIO FC placeholder)"), (AM, "motor / propulsion"), (GR, "battery pack envelope")]
def tag(d, x, y, n, r=15):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(245, 246, 248, 255), outline=(20, 22, 26, 255), width=S)
    f = F(17, True); t = str(n); b = d.textbbox((0, 0), t, font=f)
    d.text((x * S - (b[0] + b[2]) / 2, y * S - (b[1] + b[3]) / 2), t, font=f, fill=(15, 17, 20, 255))
def wrap(d, text, font, w):
    out = []; line = ""
    for wd in text.split():
        t = (line + " " + wd).strip()
        if d.textlength(t, font=font) <= w * S: line = t
        else: out.append(line); line = wd
    return out + ([line] if line else [])
manifest = []
for jf in sorted(glob.glob(os.path.join(BD, "*.json"))):
    meta = json.load(open(jf)); vn = meta["view"]
    if vn.startswith("env_"): continue
    im = Image.open(os.path.join(BD, vn + ".png")).convert("RGB"); W, H = im.size
    lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # lines
    for l in meta["lines"]:
        a, b = l["a"], l["b"]
        n = max(2, int(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 / 9))
        for i in range(n):
            if i % 2 == 0:
                p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
                d.line([p[0] * S, p[1] * S, q[0] * S, q[1] * S], fill=(235, 238, 242, 235), width=int(1.6 * S))
    # band
    items = meta["anchors"]; ncol = 2 if len(items) > 4 else 1; rows = (len(items) + ncol - 1) // ncol
    colw = (W - 60) // ncol; rh = 52; bh = rows * rh + 24
    y0 = H - bh - 34
    d.rectangle([0, y0 * S, W * S, (H - 30) * S], fill=(10, 12, 15, 215))
    for i, a in enumerate(items):
        col, row = i % ncol if ncol == 2 and False else i // rows, i % rows
        x = 30 + col * colw; y = y0 + 14 + row * rh
        tag(d, x + 15, y + 14, a["n"])
        for k, ln in enumerate(wrap(d, a["label"], F(17, True), colw - 70)[:1]): d.text(((x + 40) * S, (y + 2) * S), ln, font=F(17, True), fill=TXT)
        for k, ln in enumerate(wrap(d, a["iface"], F(15), colw - 70)[:1]): d.text(((x + 40) * S, (y + 25) * S), ln, font=F(15), fill=AM)
    for a in items:
        x, y = a["xy"]
        if not (20 < x < W - 20 and 120 < y < y0 - 10): print("WARN anchor off/band", vn, a["n"], a["xy"], "y0", y0)
        tag(d, x, y, a["n"])
    # title + key
    t, sub = T[vn]
    d.rectangle([0, 0, W * S, 86 * S], fill=(10, 12, 15, 215))
    d.text((24 * S, 12 * S), t, font=F(26, True), fill=TXT); d.text((24 * S, 50 * S), sub, font=F(16), fill=MUT)
    d.rectangle([0, 86 * S, W * S, 112 * S], fill=(10, 12, 15, 170)); xx = 24
    for col, lab in KEY:
        d.rounded_rectangle([xx * S, 94 * S, (xx + 22) * S, 106 * S], 3 * S, fill=col + (255,)); d.text(((xx + 30) * S, 91 * S), lab, font=F(15), fill=(205, 210, 216))
        xx += 30 + int(d.textlength(lab, font=F(15)) / S) + 36
    d.text((24 * S, (H - 26) * S), "PRELIMINARY concept geometry (FreeCAD Concept B master). Purchased components are ENVELOPES from published dimensions; unpublished features are placeholders. Not a fit verification.", font=F(14), fill=MUT)
    lay = lay.resize((W, H), Image.LANCZOS)
    out = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
    out.save(os.path.join(RD, vn + ".png"))
    manifest.append(dict(image="PDR/renders/integration/" + vn + ".png", base="PDR/renders/integration/_base/" + vn + ".png", title=t, caveat=sub,
                         callouts=[dict(n=a["n"], label=a["label"], interface=a["iface"]) for a in items], visible_objects=meta["visible"]))
json.dump(manifest, open(os.path.join(RD, "manifest_views.json"), "w"), indent=1)
print(len(manifest))
