"""Draw PDR annotations (callouts, dimensions, legends, lineup tags) with PIL. Run with the pdrenv python:
  pdrenv/bin/python pdr_annotate_B.py [renders_dir]
Inputs: PDR/renders/B/*.png + callouts_*.json + dim_meta.json (written by pdr_render_B.py)."""
import json, os, sys, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "PDR", "renders", "B")
CAPTION = "Concept geometry - hardware dimensions are placeholders (BOM.md); not a released drawing"
CY = (40, 200, 230); WH = (240, 242, 245); GR = (150, 156, 164); AM = (255, 176, 40); GN = (60, 210, 120)
S = 2  # supersample

def font(sz):
    for f in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf", "/Library/Fonts/Arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz * S)
    return ImageFont.load_default()

LEGEND = {  # key: (label, material/process, status)
 "plate_top": ("Top plate", "PLA, FDM printed flat plate, 3 mm (assumed)", "concept geometry; printed-part candidate"),
 "plate_bottom": ("Bottom plate", "PLA, FDM printed flat plate, 3 mm (assumed)", "concept geometry; printed-part candidate"),
 "arm_FR": ("Arm (replaceable)", "PLA, FDM printed, 6 mm clamped between plates", "concept geometry; printed-part candidate"),
 "motor_cassette_FR": ("Motor cassette", "PLA, FDM printed bolt-on mount, 3 mm", "concept geometry; printed-part candidate"),
 "motor_FR": ("Motor", "Purchased; iFlight XING2 1404 3000KV envelope (BOM.md)", "placeholder envelope; candidate part, interface unconfirmed"),
 "prop_FR": ("Propeller", "Purchased; Gemfan Hurricane 3016 tri-blade (BOM.md)", "placeholder blade geometry; candidate part"),
 "FC_ESC_stack_PLACEHOLDER": ("FC/ESC stack", "Purchased; BETAFPV F4 AIO candidate, 26 mm pattern (BOM.md)", "placeholder 32x32 board; outline unconfirmed"),
 "service_hatch": ("Service hatch", "PLA, FDM printed cover with vents, 4x captive M3", "concept geometry; printed-part candidate"),
 "battery_tray": ("Battery tray", "PLA, FDM printed underslung cradle", "concept geometry; printed-part candidate"),
 "battery_PLACEHOLDER_64x28x20": ("Battery", "Purchased; 3S 650 mAh LiPo candidate (BOM.md)", "placeholder 64x28x20 envelope; measure delivered pack"),
 "battery_strap": ("Battery strap", "Elastic/hook-loop strap (generic)", "placeholder; not selected"),
 "skid_R": ("Skid", "Bolt-on tube, PLA or rod (material TBD)", "concept geometry; material TBD"),
 "skid_strut_RF": ("Skid strut", "PLA, FDM printed, bolted to bottom plate", "concept geometry; printed-part candidate"),
 "standoff_1": ("M3 standoff", "Hex standoff between plates (generic M3)", "placeholder; length/material TBD"),
 "clamp_screw_FR_27": ("Arm-clamp screw", "M3 socket-head cap screw (generic)", "placeholder; length TBD with print tolerances"),
}
ORDER = ["plate_top", "plate_bottom", "arm_FR", "motor_cassette_FR", "motor_FR", "prop_FR", "FC_ESC_stack_PLACEHOLDER", "service_hatch",
         "battery_tray", "battery_PLACEHOLDER_64x28x20", "battery_strap", "skid_R", "skid_strut_RF", "standoff_1", "clamp_screw_FR_27"]
NUM = {k: i + 1 for i, k in enumerate(ORDER)}

def new_layer(im):
    return Image.new("RGBA", (im.width * S, im.height * S), (0, 0, 0, 0))

def merge(im, layer):
    layer = layer.resize(im.size, Image.LANCZOS)
    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")

def tag(d, x, y, n, r=15):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(245, 246, 248, 255), outline=(20, 22, 26, 255), width=S)
    f = font(17)
    t = str(n)
    b = d.textbbox((0, 0), t, font=f)
    d.text((x * S - (b[0] + b[2]) / 2, y * S - (b[1] + b[3]) / 2), t, font=f, fill=(15, 17, 20, 255))

def callouts(view, margin=64):
    im = Image.open(os.path.join(RB, f"{view}.png")).convert("RGB")
    meta = json.load(open(os.path.join(RB, f"callouts_{view}.json")))
    W, H = im.size
    k = W / meta["resolution"][0]
    items = []
    for c in meta["callouts"]:
        key = c["part"][2:]
        items.append(dict(key=key, n=NUM[key], ax=c["x"] * k, ay=c["y"] * k, label=LEGEND[key][0]))
    left = sorted([i for i in items if i["ax"] < W / 2], key=lambda i: i["ay"])
    right = sorted([i for i in items if i["ax"] >= W / 2], key=lambda i: i["ay"])
    # balance columns
    while len(left) > len(right) + 2:
        m = max(left, key=lambda i: i["ax"]); left.remove(m); right.append(m)
    while len(right) > len(left) + 2:
        m = min(right, key=lambda i: i["ax"]); right.remove(m); left.append(m)
    left.sort(key=lambda i: i["ay"]); right.sort(key=lambda i: i["ay"])
    lay = new_layer(im); d = ImageDraw.Draw(lay)
    f = font(17)
    def place(col, side):
        n = len(col)
        if not n: return
        top, bot = 110, H - 90
        step = min(64, (bot - top) / max(1, n))
        y0 = max(top, min(sum(i["ay"] for i in col) / n, bot) - step * (n - 1) / 2)
        y0 = min(y0, bot - step * (n - 1))
        for j, it in enumerate(col):
            ty = y0 + j * step
            tx = margin if side == "L" else W - margin
            it["tx"], it["ty"] = tx, ty
            d.line([(it["ax"] * S, it["ay"] * S), (tx * S, ty * S)], fill=CY + (235,), width=S * 2 // 2 + 1)
            d.ellipse([(it["ax"] - 4) * S, (it["ay"] - 4) * S, (it["ax"] + 4) * S, (it["ay"] + 4) * S], fill=CY + (255,), outline=(0, 0, 0, 200), width=S)
    place(left, "L"); place(right, "R")
    for side, col in (("L", left), ("R", right)):
        for it in col:
            tag(d, it["tx"], it["ty"], it["n"])
            b = d.textbbox((0, 0), it["label"], font=f)
            tw = (b[2] - b[0]) / S
            x = it["tx"] + 24 if side == "L" else it["tx"] - 24 - tw
            d.rounded_rectangle([(x - 6) * S, (it["ty"] - 13) * S, (x + tw + 6) * S, (it["ty"] + 13) * S], radius=4 * S, fill=(8, 10, 12, 170))
            d.text((x * S, it["ty"] * S - (b[1] + b[3]) / 2), it["label"], font=f, fill=WH + (255,))
    out = merge(im, lay)
    out.save(os.path.join(RB, f"{view}_annotated.png"))
    return items

def arrow(d, p, q, col=CY, w=2, head=11):
    """line p->q with arrowheads both ends (pixel coords at 1x)"""
    d.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill=col + (255,), width=w * S)
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    for (pt, a) in ((p, ang), (q, ang + math.pi)):
        for s_ in (-0.32, 0.32):
            e = (pt[0] + head * math.cos(a + s_), pt[1] + head * math.sin(a + s_))
            d.line([(pt[0] * S, pt[1] * S), (e[0] * S, e[1] * S)], fill=col + (255,), width=w * S)

def ext(d, p, q, col=CY):
    d.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill=col + (150,), width=S)

def text_box(d, xy, t, sz=19, anchor="mm", col=WH):
    f = font(sz)
    b = d.textbbox((0, 0), t, font=f, anchor=anchor)
    w = (b[2] - b[0]) / S; h = (b[3] - b[1]) / S
    x, y = xy
    if anchor == "mm": x0, y0 = x - w / 2, y - h / 2
    elif anchor == "lm": x0, y0 = x, y - h / 2
    elif anchor == "rm": x0, y0 = x - w, y - h / 2
    else: x0, y0 = x, y
    d.rounded_rectangle([(x0 - 6) * S, (y0 - 5) * S, (x0 + w + 6) * S, (y0 + h + 5) * S], radius=3 * S, fill=(6, 8, 10, 215))
    d.text((x0 * S - b[0] * 0 , y0 * S - 0), t, font=f, fill=col + (255,), anchor="la")

def caption(d, W, H, title):
    d.rectangle([0, (H - 46) * S, W * S, H * S], fill=(6, 8, 10, 235))
    d.text((24 * S, (H - 23) * S), CAPTION, font=font(19), fill=AM + (255,), anchor="lm")
    d.text(((W - 24) * S, (H - 23) * S), title, font=font(19), fill=GR + (255,), anchor="rm")

def dims():
    dm = json.load(open(os.path.join(RB, "dim_meta.json")))
    g = dm["geometry_mm"]
    # ---------- TOP
    im = Image.open(os.path.join(RB, "top.png")).convert("RGB"); W, H = im.size
    t = dm["top"]; ox, oy = t["origin_px"]; sx = t["px_per_100mm_x"][0] / 100; sy = t["px_per_100mm_y"][1] / 100
    P = lambda x, y: (ox + x * sx, oy + y * sy)
    lay = new_layer(im); d = ImageDraw.Draw(lay)
    R = g["prop_R_swept"]; m = g["motor_FL_xy"][0]; half = m + R
    # swept disc circles (dashed look: thin)
    for (cx, cy) in ((m, m), (m, -m), (-m, m), (-m, -m)):
        c = P(cx, cy); r = R * abs(sx)
        d.ellipse([(c[0] - r) * S, (c[1] - r) * S, (c[0] + r) * S, (c[1] + r) * S], outline=AM + (220,), width=S)
    # diagonal
    a, b = P(m, m), P(-m, -m)
    arrow(d, a, b, CY, 2)
    mid = ((a[0] + b[0]) / 2 + 150, (a[1] + b[1]) / 2 - 150)
    ext(d, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), mid)
    text_box(d, mid, f"{g['motor_diagonal']:.1f} mm  motor-to-motor diagonal", 19, "mm")
    # prop diameter (FR prop: x=+m, y=-m)
    c = P(-m, m)
    arrow(d, (c[0] - R * sx, c[1] + 0), (c[0] + R * sx, c[1]), AM, 2)
    text_box(d, (c[0], c[1] - R * abs(sy) - 24), f"prop swept-disc diameter {g['prop_disc_diameter']:.1f} mm", 19, "mm", AM)
    # span X (bottom)
    yb = P(0, -half - 20)[1]
    for x_ in (-half, half): ext(d, P(x_, -m - R * 0.2), (P(x_, 0)[0], yb + 8))
    arrow(d, (P(-half, 0)[0], yb), (P(half, 0)[0], yb), CY, 2)
    text_box(d, (P(0, 0)[0], yb), f"{g['span_x']:.1f} mm  overall span, swept props (X)", 19, "mm")
    # span Y (right)
    xr = P(half + 20, 0)[0]
    for y_ in (-half, half): ext(d, P(m + R * 0.2, y_), (xr + 8, P(0, y_)[1]))
    arrow(d, (xr, P(0, -half)[1]), (xr, P(0, half)[1]), CY, 2)
    text_box(d, (xr + 16, P(0, 0)[1]), f"{g['span_y']:.1f} mm span (Y)", 19, "lm")
    caption(d, W, H, "PP DRONE | CONCEPT B | TOP | DIMENSIONED, PRELIMINARY")
    merge(im, lay).save(os.path.join(RB, "dim_top.png"))
    # ---------- SIDE
    im = Image.open(os.path.join(RB, "side.png")).convert("RGB"); W, H = im.size
    t = dm["side"]; ox, oy = t["origin_px"]; sx = t["px_per_100mm_x"][0] / 100; sz = t["px_per_100mm_z"][1] / 100
    P = lambda x, z: (ox + x * sx, oy + z * sz)
    lay = new_layer(im); d = ImageDraw.Draw(lay)
    xr = 112
    zs = [g["z_bottom_plate"][0], g["z_bottom_plate"][1], g["z_top_plate"][0], g["z_top_plate"][1]]
    for z in zs: ext(d, P(36, z), P(xr + 6, z))
    xl = P(xr, 0)[0]
    arrow(d, (xl, P(0, zs[2])[1]), (xl, P(0, zs[3])[1]), AM, 2, 8)
    arrow(d, (xl, P(0, zs[1])[1]), (xl, P(0, zs[2])[1]), CY, 2, 9)
    arrow(d, (xl, P(0, zs[0])[1]), (xl, P(0, zs[1])[1]), AM, 2, 8)
    tx = xl + 18
    text_box(d, (tx, P(0, (zs[2] + zs[3]) / 2)[1] - 14), f"{g['plate_thickness_top']:.1f} mm  top plate", 17, "lm", AM)
    text_box(d, (tx, P(0, (zs[1] + zs[2]) / 2)[1]), f"{g['plate_spacing']:.1f} mm  plate spacing", 17, "lm")
    text_box(d, (tx, P(0, (zs[0] + zs[1]) / 2)[1] + 14), f"{g['plate_thickness_bottom']:.1f} mm  bottom plate", 17, "lm", AM)
    # overall height (left)
    xh = -112
    for z in (g["zmin"], g["zmax"]): ext(d, P(-86 if z == g["zmax"] else -42, z), P(xh - 6, z))
    arrow(d, (P(xh, 0)[0], P(0, g["zmin"])[1]), (P(xh, 0)[0], P(0, g["zmax"])[1]), CY, 2)
    text_box(d, (P(xh, 0)[0] - 14, P(0, (g["zmin"] + g["zmax"]) / 2)[1]), f"{g['height']:.1f} mm  overall height", 19, "rm")
    # span (bottom)
    half = g["span_x"] / 2
    zb = g["zmin"] - 16
    for x_ in (-half, half): ext(d, P(x_, g["zmax"] - 8), P(x_, zb - 6))
    arrow(d, (P(-half, 0)[0], P(0, zb)[1]), (P(half, 0)[0], P(0, zb)[1]), CY, 2)
    text_box(d, (P(0, 0)[0], P(0, zb)[1] - 20), f"{g['span_x']:.1f} mm  overall span, swept props", 19, "mm")
    caption(d, W, H, "PP DRONE | CONCEPT B | SIDE | DIMENSIONED, PRELIMINARY")
    merge(im, lay).save(os.path.join(RB, "dim_side.png"))

CATS = [("Motors (candidate XING2 1404 envelope)", (242, 107, 5)), ("Propellers (candidate Gemfan 3016)", (0, 140, 191)),
        ("FC/ESC stack (placeholder board)", (13, 158, 51)), ("Battery (placeholder 64x28x20)", (179, 26, 46)),
        ("Printed PLA parts (concept geometry)", (90, 94, 100)), ("Fasteners / standoffs (generic M3)", (235, 235, 230)),
        ("Strap (placeholder)", (40, 42, 46))]

def component_id():
    p = os.path.join(RB, "component_id_base.png")
    im = Image.open(p).convert("RGB"); W, H = im.size
    lay = new_layer(im); d = ImageDraw.Draw(lay)
    f = font(17)
    x0, y0 = 36, H - 70 - 36 * len(CATS) - 50
    d.rounded_rectangle([x0 * S, y0 * S, (x0 + 470) * S, (H - 70) * S], radius=6 * S, fill=(6, 8, 10, 205), outline=CY + (200,), width=S)
    d.text(((x0 + 18) * S, (y0 + 26) * S), "COMPONENT IDENTIFICATION", font=font(18), fill=CY + (255,), anchor="lm")
    for i, (t, col) in enumerate(CATS):
        y = y0 + 62 + i * 36
        d.rectangle([(x0 + 18) * S, (y - 11) * S, (x0 + 40) * S, (y + 11) * S], fill=col + (255,), outline=WH + (200,), width=S)
        d.text(((x0 + 56) * S, y * S), t, font=f, fill=WH + (255,), anchor="lm")
    d.text(((W - 24) * S, (H - 24) * S), "Illustrative colour coding; hardware shapes are placeholders (BOM.md)", font=font(18), fill=AM + (255,), anchor="rm")
    merge(im, lay).save(os.path.join(RB, "component_id.png"))

NAMES = dict(A="COMPACT TACTICAL", B="MODULAR INDUSTRIAL", C="AEROSPACE MINIMALIST", D="PROTECTIVE ROBUST")
def lineup(base_dir):
    out_png = os.path.join(base_dir, "concepts_lineup.png")
    t = json.load(open(os.path.join(base_dir, "lineup_tags.json")))
    im = Image.open(os.path.join(base_dir, "concepts_lineup_base.png")).convert("RGB")
    W, H = im.size; k = W / t["resolution"][0]
    lay = new_layer(im); d = ImageDraw.Draw(lay)
    for g in t["tags"]:
        x, y = g["x"] * k, g["y"] * k + 70 * k
        tag(d, x, y, g["tag"], 20)
        d.text((x * S, (y + 40) * S), NAMES[g["tag"]], font=font(19), fill=WH + (255,), anchor="mm")
        if g["tag"] == "B":
            d.text((x * S, (y + 66) * S), "proposed direction (DD-015)", font=font(15), fill=AM + (255,), anchor="mm")
            d.text((x * S, (y + 86) * S), "awaiting approval", font=font(15), fill=AM + (255,), anchor="mm")
    d.rectangle([0, (H - 46) * S, W * S, H * S], fill=(6, 8, 10, 235))
    d.text((24 * S, (H - 23) * S), "Concept geometry, same scale, common ground plane - hardware dims are placeholders; not released drawings", font=font(19), fill=AM + (255,), anchor="lm")
    merge(im, lay).save(out_png)

def legend_json(items_hero, items_exp):
    out = []
    for k in ORDER:
        lab, mat, st = LEGEND[k]
        out.append(dict(number=NUM[k], part=f"B_{k}", label=lab, material_process=mat, status=st,
                        in_hero=any(i["key"] == k for i in items_hero), in_exploded=any(i["key"] == k for i in items_exp)))
    json.dump(out, open(os.path.join(RB, "legend.json"), "w"), indent=1)

if __name__ == "__main__":
    what = sys.argv[2].split(",") if len(sys.argv) > 2 else ["callouts", "dims", "cid"]
    ih = ie = []
    if "callouts" in what:
        ih = callouts("hero"); ie = callouts("exploded"); legend_json(ih, ie)
    if "dims" in what: dims()
    if "cid" in what: component_id()
    if "lineup" in what: lineup(RB if RB.endswith("_lowres") else os.path.dirname(RB.rstrip("/")))
