"""Build dark-panel component cards from downloaded manufacturer/retailer photos (identification only).
Usage: pdrenv/bin/python -I component_cards.py <dl_dir> ; writes PDR/figures/components/<id>_photo.png and component_image_sources.json."""
import sys, os, json, hashlib
from PIL import Image, ImageDraw, ImageFont
dl = sys.argv[1]
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
OUT = os.path.join(ROOT, "PDR", "figures", "components")
BG = (13, 15, 18); PANEL = (20, 23, 28); TXT = (230, 232, 235); MUT = (139, 145, 153); AMB = (242, 169, 59); CY = (63, 208, 224); GR = (76, 195, 138)
def F(sz, bold=False):
    for f in (("/System/Library/Fonts/Helvetica.ttc",) if True else ()):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz, index=1 if bold else 0)
    return ImageFont.load_default()
ACC = "2026-12-20"
C = [
 dict(id="motor", file="motor_og.png", img_url="https://cdn.iflight.com/oss/20260717/085900/admin15/43313.png",
      page="https://shop.iflight.com/xing2-1404-toothpick-ultralight-build-unibell-pro3383", pub="iFlight", name="iFlight XING2 1404 3000KV brushless motor", cid="MOT-01 (qty 4)", acc=CY,
      specs=["dia 19.9 x 18.4 mm body", "Mount 9 x 9 mm, 4x M2 (hole dia 2 mm)", "Shaft dia 1.5 mm, protrusion 4 mm", "Mass 9.1 g; 3-4S; lead 120 mm 26AWG"],
      note="Page og:image of the 3000KV product page; the variant is not confirmed from the image itself. Prop retention is not published."),
 dict(id="prop", file="prop1.jpg", img_url="https://cdn.shopify.com/s/files/1/1285/4651/products/gemfan-gemfan-hurricane-3016-durable-tri-blade-3-prop-4-pack-1-5mm-choose-your-color-prop-13720602050673.jpg?v=1762440535",
      page="https://www.racedayquads.com/products/gemfan-hurricane-3016-durable-tri-blade-3-prop-4-pack-1-5mm-choose-your-color", pub="RaceDayQuads (retailer)", name="Gemfan Hurricane 3016 tri-blade propeller, 1.5 mm bore", cid="PRP-01 (2 packs = 8 props)", acc=AMB,
      specs=["dia 76.49 mm, pitch 1.6 in, 3 blades", "Hub thickness 5.5 mm; bore 1.5 mm", "Max blade width 8.84 mm", "Mass 1.18 g listed (1.24 g BETAFPV)"],
      note="Retailer photo shows two props; colours vary by listing. No official Gemfan page found."),
 dict(id="aio_fc", file="aio1.jpg", img_url="https://cdn.shopify.com/s/files/1/1778/6615/files/567042f830a15bcefdc659371169a57e_c3a729eb-80b1-4c32-a3f6-01c8ecf745cb.jpg?v=1691996777",
      page="https://betafpv.com/products/f4-2-3s-20a-aio-fc-v1", pub="BETAFPV", name="BETAFPV F4 2-3S 20A AIO FC V1 (FC + 4-in-1 ESC + ELRS RX)", cid="AIO-01 (qty 1)", acc=CY,
      specs=["Mount pattern 26 x 26 mm", "Hole dia, board outline, height: NOT published", "20 A continuous / 25 A peak ESC; 2-3S", "Mass 5.58 g (no motor connectors)"],
      note="Photo is not dimensioned: no outline or proportion may be taken from it. Motor-pad labels not published."),
 dict(id="battery", file="bat1.jpg", img_url="https://cdn.shopify.com/s/files/1/1285/4651/files/gnb-rdq-series-11-1v-3s-650mah-80c-lipo-micro-battery-square-type-xt30-battery-30742537797745.jpg?v=1762442860",
      page="https://www.racedayquads.com/products/rdq-series-11-1v-3s-650mah-80c-lipo-micro-battery-square-type-xt30", pub="RaceDayQuads (retailer)", name="RDQ Series 11.1 V 3S 650 mAh 80C LiPo, XT30", cid="BAT-01 (qty 1)", acc=GR,
      specs=["64 x 28 x 20 mm (L x W x H), seller data", "3S1P, 11.1 V nominal, 650 mAh, XT30", "Mass 62 g +/- 2 g", "Balance plug type: not stated"],
      note="Balance-lead type is not read from the photo. Delivered pack dimensions to be measured."),
 dict(id="radio", file="radio1.jpg", img_url="https://cdn.shopify.com/s/files/1/0701/8066/7584/files/POCKET-1000x1000-Charcoal-1.jpg?v=1750061505",
      page="https://radiomasterrc.com/products/pocket-radio-controller-m2", pub="RadioMaster", name="RadioMaster Pocket Radio Controller (M2), ELRS", cid="TX-01 (qty 1) - ground equipment", acc=MUT,
      specs=["156.6 x 65.1 x 125.3 mm (folded)", "ELRS 2.4 GHz, EdgeTX", "Supply 6.6-8.4 V (2x 18650, not included)", "Mass 288 g"],
      note="Ground equipment; not part of the aircraft. Variant/colour not asserted from the image."),
 dict(id="charger", file="chg1.png", img_url="https://www.skyrc.com/image/cache/catalog/product/thumbimg/V2/charger/100219-900x900.png",
      page="https://www.skyrc.com/e3S", pub="SkyRC", name="SkyRC e3S balance charger (SK-100219)", cid="CHG-01 (qty 1, PROPOSED) - ground equipment", acc=MUT,
      specs=["92 x 58 x 36 mm", "2S/3S LiPo/LiHV/LiFe; 3S charge 1.60 A +/-10%", "AC 100-240 V, 20 W", "Mass 104 g; balance connector type not named"],
      note="Status: proposed. US plug SKU and price unresolved. Ground equipment."),
 dict(id="xt30", file="xt30_1.jpg", img_url="https://cdn.shopify.com/s/files/1/1285/4651/products/fpvelite-16awg-xt30-pigtail-w-capacitor-hardware-12099001155697.jpg?v=1762440384",
      page="https://www.racedayquads.com/products/xt30-pigtail-w-capacitor", pub="RaceDayQuads (retailer)", name="16AWG XT30 pigtail with capacitor (spare)", cid="ANC-01 (qty 0, PROPOSED spare)", acc=CY,
      specs=["XT30 connector, 16 AWG, 70 mm lead", "16 V 100 uF capacitor", "Mass 4.5 g", "AIO kit already includes an XT30 cord + capacitor"],
      note="Shows the spare pigtail (proposed, not the connector on the baseline pack or AIO). Illustrates the XT30 interface only."),
 dict(id="strap", file="strap1.jpg", img_url="https://cdn.shopify.com/s/files/1/1285/4651/products/victope-rdq-180mm-kevlar-micro-battery-strap-w-woven-rubber-grip-metal-buckle-3pk-strap-13121230700657.jpg?v=1762440455",
      page="https://www.racedayquads.com/products/rdq-180mm-kevlar-micro-battery-strap-w-woven-rubber-grip-metal-buckle-3pk", pub="RaceDayQuads (retailer)", name="RDQ 180 mm Kevlar micro battery strap, rubber grip, metal buckle (3PK)", cid="ANC-09 (PROPOSED)", acc=GR,
      specs=["Length 180 mm (TBC), width 10 mm", "Mass 3 g each", "Thickness: not published", "Route through plates: not designed"],
      note="Status: proposed. Strap thickness unpublished, so slot fit is unverified."),
]
def wrap(d, text, font, w):
    out = []; line = ""
    for word in text.split():
        t = (line + " " + word).strip()
        if d.textlength(t, font=font) <= w: line = t
        else: out.append(line); line = word
    if line: out.append(line)
    return out
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
meta = []
for c in C:
    src = os.path.join(dl, c["file"])
    im = Image.open(src).convert("RGBA")
    card = Image.new("RGB", (1600, 900), BG); d = ImageDraw.Draw(card)
    # light inset
    box = (40, 40, 800, 860)
    d.rounded_rectangle(box, 18, fill=(244, 245, 247))
    im.thumbnail((700, 700), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (244, 245, 247, 255)); bg.alpha_composite(im)
    card.paste(bg.convert("RGB"), (40 + (760 - im.width) // 2, 40 + (820 - im.height) // 2))
    d.rounded_rectangle(box, 18, outline=c["acc"], width=3)
    x = 850; y = 50
    d.text((x, y), c["cid"], font=F(24, True), fill=c["acc"]); y += 44
    for ln in wrap(d, c["name"], F(40, True), 720): d.text((x, y), ln, font=F(40, True), fill=TXT); y += 50
    y += 14; d.text((x, y), "Published data (manufacturer / retailer claims)", font=F(22, True), fill=MUT); y += 36
    for s in c["specs"]:
        for k, ln in enumerate(wrap(d, s, F(25), 690)):
            d.text((x + (0 if k == 0 else 24), y), ("- " if k == 0 else "") + ln, font=F(25), fill=TXT); y += 34
    y += 14
    for ln in wrap(d, "Note: " + c["note"], F(22), 720): d.text((x, y), ln, font=F(22), fill=AMB); y += 30
    # caption block
    cap = [("Image: " + c["pub"] + ", accessed " + ACC, TXT), ("Product page: " + c["page"], MUT), ("Image file: " + c["img_url"].split("?")[0], MUT),
           ("manufacturer/retailer image, used for identification only", AMB)]
    lines = []
    for t, col in cap:
        for ln in wrap(d, t, F(17), 730) if d.textlength(t, font=F(17)) > 730 else [t]:
            lines.append((ln, col))
    # long URLs: hard-wrap
    flat = []
    for t, col in lines:
        while d.textlength(t, font=F(17)) > 730:
            n = len(t)
            while d.textlength(t[:n], font=F(17)) > 730: n -= 1
            flat.append((t[:n], col)); t = t[n:]
        flat.append((t, col))
    yy = 860 - 24 * len(flat)
    d.line([(x, yy - 12), (1560, yy - 12)], fill=(42, 47, 54), width=2)
    for t, col in flat: d.text((x, yy), t, font=F(17), fill=col); yy += 24
    outp = os.path.join(OUT, f"{c['id']}_photo.png"); card.save(outp)
    meta.append(dict(id=c["id"], card=os.path.relpath(outp, ROOT), source_file=c["file"], source_sha256=sha(src), source_bytes=os.path.getsize(src),
                     image_url=c["img_url"], page_url=c["page"], publisher=c["pub"], accessed=ACC, http_status=200))
json.dump(meta, open(os.path.join(OUT, "component_image_sources.json"), "w"), indent=1)
print(len(meta))
