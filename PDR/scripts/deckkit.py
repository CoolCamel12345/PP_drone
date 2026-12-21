"""Minimal slide toolkit with two backends: native editable PPTX (python-pptx) and PDF (reportlab).
Layout (text wrapping, table row heights) is measured once with Arial metrics so both outputs agree.
Units are inches; slide is 13.333 x 7.5. Colours are hex strings."""
import os, hashlib
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.colors import HexColor
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

W, H = 13.333, 7.5
BG = "#0d0f12"; PANEL = "#14171c"; PANEL2 = "#191d23"; LINE = "#2a2f36"
TXT = "#e6e8eb"; MUTED = "#8b9199"; CYAN = "#3fd0e0"; AMBER = "#f2a93b"; GREEN = "#4cc38a"; RED = "#e5534b"; WHITE = "#ffffff"

_ARIAL = "/System/Library/Fonts/Supplemental/Arial.ttf"
_ARIALB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
pdfmetrics.registerFont(TTFont("Arial", _ARIAL))
pdfmetrics.registerFont(TTFont("Arial-Bold", _ARIALB))
ASC = 0.905
LH = 1.15  # line height factor (PowerPoint single spacing for Arial is ~1.15)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "img")
os.makedirs(CACHE, exist_ok=True)


def sw(text, size, bold=False):
    return pdfmetrics.stringWidth(text, "Arial-Bold" if bold else "Arial", size)


def _run(r):
    if isinstance(r, str):
        return (r, {})
    if isinstance(r, dict):
        return (r.get("text", ""), {k: v for k, v in r.items() if k in ("bold", "color")})
    return r


def _norm_para(p, base):
    """-> dict(runs=[(text, style)], size, color, bold, bullet, after, align)"""
    d = dict(size=base["size"], color=base["color"], bold=base["bold"], bullet=None, after=base.get("after", 0), align=base["align"], runs=None)
    if isinstance(p, str):
        d["runs"] = [(p, {})]
    elif isinstance(p, list):
        d["runs"] = [_run(r) for r in p]
    else:
        q = dict(p)
        t = q.pop("text", "")
        d["runs"] = [(t, {})] if isinstance(t, str) else [_run(r) for r in t]
        d.update({k: v for k, v in q.items() if k in d})
    return d


def wrap_para(d, width):
    """Return list of lines; each line = list of (word_text, style dict with bold,color); width in inches."""
    indent = 0.17 * (d["size"] / 12.0) if d["bullet"] else 0.0
    maxw = (width - indent) * 72.0
    words = []
    for t, st in d["runs"]:
        b = st.get("bold", d["bold"]); c = st.get("color", d["color"])
        parts = t.split(" ")
        for i, w in enumerate(parts):
            words.append((w, dict(bold=b, color=c), i < len(parts) - 1))
    lines, cur, curw = [], [], 0.0
    for w, st, sp in words:
        if "\n" in w:   # explicit newline inside a run
            segs = w.split("\n")
            for si, sg in enumerate(segs):
                if si > 0:
                    lines.append(cur); cur, curw = [], 0.0
                if sg:
                    ww = sw(sg, d["size"], st["bold"])
                    cur.append((sg + (" " if sp and si == len(segs) - 1 else ""), st)); curw += ww
            continue
        ww = sw(w, d["size"], st["bold"]); spw = sw(" ", d["size"], st["bold"])
        if cur and curw + ww > maxw:
            lines.append(cur); cur, curw = [], 0.0
        cur.append((w + (" " if sp else ""), st)); curw += ww + (spw if sp else 0)
    lines.append(cur)
    return lines, indent


def measure(content, width, size=12, color=TXT, bold=False, after=0, align="l"):
    base = dict(size=size, color=color, bold=bold, after=after, align=align)
    if isinstance(content, (str, dict)):
        content = [content]
    h = 0.0
    for p in content:
        d = _norm_para(p, base)
        lines, _ = wrap_para(d, width)
        h += len(lines) * d["size"] * LH / 72.0 + d["after"] / 72.0
    return h


class Slide:
    def __init__(self, deck, bg=BG):
        self.deck, self.items, self.notes, self.bg = deck, [], "", bg
        self.warn = []

    def rect(self, x, y, w, h, fill=None, line=None, lw=0.75, r=0.0, dash=False):
        self.items.append(("rect", dict(x=x, y=y, w=w, h=h, fill=fill, line=line, lw=lw, r=r, dash=dash)))

    def line(self, x1, y1, x2, y2, color=LINE, lw=0.75, dash=False):
        self.items.append(("line", dict(x1=x1, y1=y1, x2=x2, y2=y2, color=color, lw=lw, dash=dash)))

    def text(self, x, y, w, h, content, size=12, color=TXT, bold=False, align="l", anchor="t", after=0):
        base = dict(size=size, color=color, bold=bold, after=after, align=align)
        if isinstance(content, (str, dict)):
            content = [content]
        paras = [_norm_para(p, base) for p in content]
        th = 0.0
        for d in paras:
            lines, _ = wrap_para(d, w)
            th += len(lines) * d["size"] * LH / 72.0 + d["after"] / 72.0
        if th > h + 0.02:
            first = paras[0]["runs"][0][0][:40] if paras and paras[0]["runs"] else ""
            self.warn.append(f"overflow {th:.2f}>{h:.2f} in box at ({x:.1f},{y:.1f}) '{first}'")
        self.items.append(("text", dict(x=x, y=y, w=w, h=h, paras=paras, anchor=anchor, th=th)))
        return th

    def image(self, path, x, y, w, h, fit="contain", kind="auto", crop_top=0, align="c", crop=None):
        """fit contain|cover; crop_top = pixels trimmed from the top of the source first."""
        im = Image.open(path)
        if crop:
            im = im.crop(tuple(crop))
        elif crop_top:
            im = im.crop((0, crop_top, im.width, im.height))
        iw, ih = im.size
        if fit == "cover":
            tr = w / h
            if iw / ih > tr:
                nw = int(ih * tr); l = (iw - nw) // 2 if align == "c" else (0 if align == "l" else iw - nw)
                im = im.crop((l, 0, l + nw, ih))
            else:
                nh = int(iw / tr); t = (ih - nh) // 2
                im = im.crop((0, t, iw, t + nh))
            bx, by, bw, bh = x, y, w, h
        else:
            sc = min(w / (iw / 100.0), h / (ih / 100.0)) / 100.0   # inches per pixel
            bw, bh = iw * sc, ih * sc
            bx = x + (w - bw) / 2 if align == "c" else (x if align == "l" else x + w - bw)
            by = y + (h - bh) / 2
        maxpx = int(max(bw, 0.5) * 220)
        if im.width > maxpx:
            im = im.resize((maxpx, int(im.height * maxpx / im.width)), Image.LANCZOS)
        ext = path.lower().rsplit(".", 1)[-1]
        jpeg = (kind == "jpg") or (kind == "auto" and "renders" in path.replace("\\", "/"))
        key = hashlib.md5(f"{path}{crop_top}{crop}{fit}{bw:.3f}{bh:.3f}{jpeg}".encode()).hexdigest()[:12]
        out = os.path.join(CACHE, key + (".jpg" if jpeg else ".png"))
        if not os.path.exists(out):
            im = im.convert("RGB")
            im.save(out, quality=90) if jpeg else im.save(out)
        self.items.append(("image", dict(path=out, x=bx, y=by, w=bw, h=bh)))
        return bx, by, bw, bh

    def chip(self, x, y, label, color=CYAN, size=8.5, fg=BG):
        w = sw(label, size, True) / 72.0 + 0.16
        self.rect(x, y, w, size * 1.5 / 72.0 + 0.04, fill=color, r=0.04)
        self.text(x + 0.08, y + 0.025, w, 0.2, label, size=size, color=fg, bold=True)
        return w

    def table(self, x, y, colw, rows, size=9.5, header=True, hsize=None, pad=0.06, zebra=True, minh=0.0, maxh=None, hfill=PANEL2, hcolor=CYAN):
        """rows: list of lists; cell = str | dict(text=..., color=, bold=, fill=). Returns bottom y."""
        cy = y
        for ri, row in enumerate(rows):
            is_h = header and ri == 0
            sz = (hsize or size) if is_h else size
            cells = []
            for ci, c in enumerate(row):
                d = dict(text=c) if isinstance(c, str) else dict(c)
                cells.append(d)
            rh = minh
            for ci, d in enumerate(cells):
                t = d["text"]
                th = measure(t, colw[ci] - 2 * pad, size=sz, bold=is_h or d.get("bold", False))
                rh = max(rh, th + 2 * pad)
            cx = x
            for ci, d in enumerate(cells):
                fill = d.get("fill") or (hfill if is_h else (PANEL if (zebra and ri % 2) else BG))
                self.rect(cx, cy, colw[ci], rh, fill=fill, line=LINE, lw=0.5)
                self.text(cx + pad, cy + pad, colw[ci] - 2 * pad, rh - pad, d["text"] if not isinstance(d["text"], str) else d["text"],
                          size=sz, color=d.get("color", hcolor if is_h else TXT), bold=is_h or d.get("bold", False))
                cx += colw[ci]
            cy += rh
        if maxh and cy - y > maxh + 0.01:
            self.warn.append(f"table overflow {cy-y:.2f}>{maxh:.2f} at y={y:.1f}")
        return cy


class Deck:
    def __init__(self):
        self.slides = []

    def slide(self, bg=BG):
        s = Slide(self, bg); self.slides.append(s); return s

    # ------------------------------------------------------------ PPTX
    def save_pptx(self, path, title="", author=""):
        prs = Presentation(); prs.slide_width = Inches(W); prs.slide_height = Inches(H)
        prs.core_properties.title = title; prs.core_properties.author = author
        blank = prs.slide_layouts[6]
        rgb = lambda h: RGBColor.from_string(h.lstrip("#").upper())
        for s in self.slides:
            sl = prs.slides.add_slide(blank)
            sl.background.fill.solid(); sl.background.fill.fore_color.rgb = rgb(s.bg)
            for kind, d in s.items:
                if kind == "rect":
                    shp = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if d["r"] else MSO_SHAPE.RECTANGLE, Inches(d["x"]), Inches(d["y"]), Inches(d["w"]), Inches(d["h"]))
                    if d["r"]:
                        shp.adjustments[0] = min(0.5, d["r"] / max(min(d["w"], d["h"]), 0.01))
                    if d["fill"]:
                        shp.fill.solid(); shp.fill.fore_color.rgb = rgb(d["fill"])
                    else:
                        shp.fill.background()
                    if d["line"]:
                        shp.line.color.rgb = rgb(d["line"]); shp.line.width = Pt(d["lw"])
                        if d["dash"]:
                            shp.line.dash_style = 4
                    else:
                        shp.line.fill.background()
                    shp.shadow.inherit = False
                elif kind == "line":
                    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(d["x1"]), Inches(d["y1"]), Inches(d["x2"]), Inches(d["y2"]))
                    c.line.color.rgb = rgb(d["color"]); c.line.width = Pt(d["lw"])
                    if d["dash"]:
                        c.line.dash_style = 4
                elif kind == "image":
                    sl.shapes.add_picture(d["path"], Inches(d["x"]), Inches(d["y"]), Inches(d["w"]), Inches(d["h"]))
                elif kind == "text":
                    tb = sl.shapes.add_textbox(Inches(d["x"]), Inches(d["y"]), Inches(d["w"]), Inches(d["h"]))
                    tf = tb.text_frame; tf.word_wrap = True
                    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                    tf.vertical_anchor = MSO_ANCHOR.MIDDLE if d["anchor"] == "m" else MSO_ANCHOR.TOP
                    for pi, pd in enumerate(d["paras"]):
                        p = tf.paragraphs[0] if pi == 0 else tf.add_paragraph()
                        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[pd["align"]]
                        p.line_spacing = 1.0
                        if pd["after"]:
                            p.space_after = Pt(pd["after"])
                        if pd["bullet"]:
                            pPr = p._p.get_or_add_pPr()
                            ind = int(Inches(0.17 * pd["size"] / 12.0))
                            pPr.set("marL", str(ind)); pPr.set("indent", str(-ind))
                            bc = etree.SubElement(pPr, qn("a:buClr")); sc = etree.SubElement(bc, qn("a:srgbClr")); sc.set("val", CYAN.lstrip("#").upper())
                            bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", pd["bullet"])
                        for t, st in pd["runs"]:
                            r = p.add_run(); r.text = t
                            f = r.font; f.name = "Arial"; f.size = Pt(pd["size"]); f.bold = st.get("bold", pd["bold"])
                            f.color.rgb = rgb(st.get("color", pd["color"]))
            if s.notes:
                sl.notes_slide.notes_text_frame.text = s.notes
        prs.save(path)

    # ------------------------------------------------------------ PDF
    def save_pdf(self, path):
        c = rl_canvas.Canvas(path, pagesize=(W * 72, H * 72))
        c.setTitle("PP Drone Preliminary Design Review")
        Y = lambda y: (H - y) * 72.0
        for s in self.slides:
            c.setFillColor(HexColor(s.bg)); c.rect(0, 0, W * 72, H * 72, stroke=0, fill=1)
            for kind, d in s.items:
                if kind == "rect":
                    if d["fill"]:
                        c.setFillColor(HexColor(d["fill"]))
                    if d["line"]:
                        c.setStrokeColor(HexColor(d["line"])); c.setLineWidth(d["lw"])
                    c.setDash(3, 2) if d["dash"] else c.setDash()
                    x, y, w, h = d["x"] * 72, Y(d["y"] + d["h"]), d["w"] * 72, d["h"] * 72
                    if d["r"]:
                        c.roundRect(x, y, w, h, min(d["r"] * 72, min(w, h) / 2), stroke=1 if d["line"] else 0, fill=1 if d["fill"] else 0)
                    else:
                        c.rect(x, y, w, h, stroke=1 if d["line"] else 0, fill=1 if d["fill"] else 0)
                    c.setDash()
                elif kind == "line":
                    c.setStrokeColor(HexColor(d["color"])); c.setLineWidth(d["lw"])
                    c.setDash(3, 2) if d["dash"] else c.setDash()
                    c.line(d["x1"] * 72, Y(d["y1"]), d["x2"] * 72, Y(d["y2"])); c.setDash()
                elif kind == "image":
                    c.drawImage(d["path"], d["x"] * 72, Y(d["y"] + d["h"]), d["w"] * 72, d["h"] * 72)
                elif kind == "text":
                    ty = d["y"]
                    if d["anchor"] == "m":
                        ty = d["y"] + (d["h"] - d["th"]) / 2
                    cy = ty * 72.0
                    for pd in d["paras"]:
                        lines, indent = wrap_para(pd, d["w"])
                        for li, ln in enumerate(lines):
                            base_y = H * 72 - (cy + pd["size"] * ASC)
                            lw_pt = sum(sw(t, pd["size"], st["bold"]) for t, st in ln)
                            x0 = d["x"] * 72 + indent * 72
                            avail = (d["w"] - indent) * 72
                            if pd["align"] == "c":
                                x0 += (avail - lw_pt) / 2
                            elif pd["align"] == "r":
                                x0 += avail - lw_pt
                            if pd["bullet"] and li == 0:
                                c.setFillColor(HexColor(CYAN)); c.setFont("Arial-Bold", pd["size"])
                                c.drawString(d["x"] * 72, base_y, pd["bullet"])
                            xx = x0
                            for t, st in ln:
                                c.setFillColor(HexColor(st["color"])); c.setFont("Arial-Bold" if st["bold"] else "Arial", pd["size"])
                                c.drawString(xx, base_y, t); xx += sw(t, pd["size"], st["bold"])
                            cy += pd["size"] * LH
                        cy += pd["after"]
            c.showPage()
        c.save()
