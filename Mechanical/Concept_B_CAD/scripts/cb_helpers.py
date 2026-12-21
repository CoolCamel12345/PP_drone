"""Shared FreeCAD helpers for the PP Drone Concept B CAD (PRELIMINARY; derived from the concept sprint helpers, original untouched).

Run build scripts with:
  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd Mechanical/scripts/freecad/build_concept_B.py

Conventions: mm, degrees, frame X forward / Y left / Z up. All parameters live in the
spreadsheet 'Params' (unitless cells, unit column states the unit). Sketch constraints and
Pad/Pocket lengths are bound to Params via expressions. Hardware-dependent values are PLACEHOLDERS.
"""
import math
import os
import re
import sys

import FreeCAD as App
import Part
import Sketcher
from FreeCAD import Placement, Rotation, Vector

ROOT = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
_IDENT = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\b")
_MATHF = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "pi": math.pi}


class Ctx:
    """Document + parameter context."""

    def __init__(self, docname, params):
        self.doc = App.newDocument(docname)
        self.P = {}
        self.params = params
        ss = self.doc.addObject("Spreadsheet::Sheet", "Params")
        self.ss = ss
        ss.set("A1", "alias")
        ss.set("B1", "value")
        ss.set("C1", "unit")
        ss.set("D1", "status / comment")
        for i, (alias, val, unit, note) in enumerate(params, start=2):
            if isinstance(val, str):
                num = self.num(val)
                ss.set("B%d" % i, "=" + val)
            else:
                num = float(val)
                ss.set("B%d" % i, repr(num))
            ss.setAlias("B%d" % i, alias)
            ss.set("A%d" % i, alias)
            ss.set("C%d" % i, unit)
            ss.set("D%d" % i, note)
            self.P[alias] = num
        self.doc.recompute()

    # ---- expression handling -------------------------------------------------
    def num(self, v):
        if isinstance(v, (int, float)):
            return float(v)
        env = dict(_MATHF)
        env.update(self.P)
        return float(eval(v, {"__builtins__": {}}, env))

    def ex(self, v):
        """-> (numeric value, FreeCAD expression string or None)"""
        if isinstance(v, (int, float)):
            return float(v), None
        s = _IDENT.sub(lambda m: ("Params." + m.group(0)) if m.group(0) in self.P else m.group(0), v)
        return self.num(v), s

    def is_zero_literal(self, v):
        return isinstance(v, (int, float)) and abs(v) < 1e-12


# ---- bodies / sketches ---------------------------------------------------------
def make_body(ctx, name, label=None):
    b = ctx.doc.addObject("PartDesign::Body", name)
    if label:
        b.Label = label
    return b


def _plane(body, role):
    return [o for o in body.Origin.OriginFeatures if o.Role == role][0]


def mk_sketch(ctx, body, name, plane="XY", z=0):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = (_plane(body, plane + "_Plane"), [""])
    sk.MapMode = "FlatFace"
    n, e = ctx.ex(z)
    sk.AttachmentOffset = Placement(Vector(0, 0, n), Rotation())
    if e:
        sk.setExpression("AttachmentOffset.Base.z", e)
    return sk


def _dim(ctx, sk, kind, args, value, name):
    n, e = ctx.ex(value)
    i = sk.addConstraint(Sketcher.Constraint(kind, *args, n))
    sk.renameConstraint(i, name)
    if e:
        sk.setExpression("Constraints." + name, e)


def _pos(ctx, sk, geo, pt, x, y, tag):
    """Fix point (geo,pt) at (x,y) from the sketch origin using named distance constraints."""
    if ctx.is_zero_literal(x) and ctx.is_zero_literal(y):
        sk.addConstraint(Sketcher.Constraint("Coincident", geo, pt, -1, 1))
        return
    if ctx.is_zero_literal(x):
        sk.addConstraint(Sketcher.Constraint("PointOnObject", geo, pt, -2))
    else:
        _dim(ctx, sk, "DistanceX", (-1, 1, geo, pt), x, tag + "_x")
    if ctx.is_zero_literal(y):
        sk.addConstraint(Sketcher.Constraint("PointOnObject", geo, pt, -1))
    else:
        _dim(ctx, sk, "DistanceY", (-1, 1, geo, pt), y, tag + "_y")


def add_rect(ctx, sk, tag, cx, cy, w, h):
    """Constrained rectangle centred on (cx,cy) with named width/height (<tag>_w, <tag>_h)."""
    n = lambda v: ctx.num(v)
    x0, y0 = n(cx) - n(w) / 2, n(cy) - n(h) / 2
    x1, y1 = x0 + n(w), y0 + n(h)
    g = sk.GeometryCount
    pts = [Vector(x0, y0, 0), Vector(x1, y0, 0), Vector(x1, y1, 0), Vector(x0, y1, 0)]
    for k in range(4):
        sk.addGeometry(Part.LineSegment(pts[k], pts[(k + 1) % 4]), False)
    for k in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", g + k, 2, g + (k + 1) % 4, 1))
    sk.addConstraint(Sketcher.Constraint("Horizontal", g))
    sk.addConstraint(Sketcher.Constraint("Horizontal", g + 2))
    sk.addConstraint(Sketcher.Constraint("Vertical", g + 1))
    sk.addConstraint(Sketcher.Constraint("Vertical", g + 3))
    _dim(ctx, sk, "DistanceX", (g, 1, g, 2), w, tag + "_w")
    _dim(ctx, sk, "DistanceY", (g + 1, 1, g + 1, 2), h, tag + "_h")
    sx = "(%s)-(%s)/2" % (cx, w)
    sy = "(%s)-(%s)/2" % (cy, h)
    _pos(ctx, sk, g, 1, sx if isinstance(cx, str) or isinstance(w, str) else x0,
         sy if isinstance(cy, str) or isinstance(h, str) else y0, tag + "_c")
    return g


def add_circles(ctx, sk, tag, pts, d):
    """Circles of equal named diameter <tag>_d at pts [(x,y)...] (each coord number or expression)."""
    first = None
    for k, (x, y) in enumerate(pts):
        g = sk.GeometryCount
        sk.addGeometry(Part.Circle(Vector(ctx.num(x), ctx.num(y), 0), Vector(0, 0, 1), ctx.num(d) / 2), False)
        if first is None:
            first = g
            _dim(ctx, sk, "Diameter", (g,), d, tag + "_d")
        else:
            sk.addConstraint(Sketcher.Constraint("Equal", first, g))
        _pos(ctx, sk, g, 3, x, y, "%s_c%d" % (tag, k))
    return first


def add_polygon(ctx, sk, tag, verts):
    """Closed polygon; every vertex dimensioned from the origin (named <tag>_v<k>_x/_y)."""
    nv = len(verts)
    g = sk.GeometryCount
    V = [Vector(ctx.num(x), ctx.num(y), 0) for x, y in verts]
    for k in range(nv):
        sk.addGeometry(Part.LineSegment(V[k], V[(k + 1) % nv]), False)
    for k in range(nv):
        sk.addConstraint(Sketcher.Constraint("Coincident", g + k, 2, g + (k + 1) % nv, 1))
    for k, (x, y) in enumerate(verts):
        _pos(ctx, sk, g + k, 1, x, y, "%s_v%d" % (tag, k))
    return g


# ---- features --------------------------------------------------------------------
def pad(ctx, body, sk, length, name, mid=False, reverse=False):
    p = body.newObject("PartDesign::Pad", name)
    p.Profile = sk
    n, e = ctx.ex(length)
    p.Length = n
    if e:
        p.setExpression("Length", e)
    p.SideType = 'Symmetric' if mid else 'One side'
    p.Reversed = reverse
    ctx.doc.recompute()
    return p


def pocket(ctx, body, sk, name, length=None, mid=False, reverse=False):
    p = body.newObject("PartDesign::Pocket", name)
    p.Profile = sk
    if length is None:
        p.Type = 1  # ThroughAll
    else:
        n, e = ctx.ex(length)
        p.Length = n
        if e:
            p.setExpression("Length", e)
    p.SideType = 'Symmetric' if mid else 'One side'
    p.Reversed = reverse
    ctx.doc.recompute()
    return p


def fillet_vertical(ctx, body, radius, name, zmin=None, zmax=None, filt=None):
    """Fillet vertical (Z-parallel) straight edges of the current tip. Returns feature or None."""
    tip = body.Tip
    names = []
    for i, e in enumerate(tip.Shape.Edges):
        if not isinstance(e.Curve, Part.Line):
            continue
        d = e.Vertexes[1].Point - e.Vertexes[0].Point
        if d.Length < 1e-6 or abs(d.z) / d.Length < 0.999:
            continue
        zc = e.CenterOfMass.z
        if zmin is not None and zc < zmin:
            continue
        if zmax is not None and zc > zmax:
            continue
        if filt and not filt(e):
            continue
        names.append("Edge%d" % (i + 1))
    if not names:
        return None
    f = body.newObject("PartDesign::Fillet", name)
    f.Base = (tip, names)
    n, e = ctx.ex(radius)
    f.Radius = n
    if e:
        f.setExpression("Radius", e)
    ctx.doc.recompute()
    if (not f.isValid()) or f.Shape.isNull():
        print("WARN fillet failed:", name)
        ctx.doc.removeObject(f.Name)
        return None
    return f


def chamfer_top_edges(ctx, body, size, name, zmin):
    tip = body.Tip
    names = []
    for i, e in enumerate(tip.Shape.Edges):
        if e.CenterOfMass.z >= zmin - 1e-6 and all(abs(v.Point.z - e.Vertexes[0].Point.z) < 1e-6 for v in e.Vertexes):
            names.append("Edge%d" % (i + 1))
    if not names:
        return None
    f = body.newObject("PartDesign::Chamfer", name)
    f.Base = (tip, names)
    n, e = ctx.ex(size)
    f.Size = n
    if e:
        f.setExpression("Size", e)
    ctx.doc.recompute()
    if (not f.isValid()) or f.Shape.isNull():
        print("WARN chamfer failed:", name)
        ctx.doc.removeObject(f.Name)
        return None
    return f


def simple_extrude(ctx, body, tag, kind, w, h, length, plane="XY", z=0, cx=0, cy=0, mid=False):
    """Quick parametric rect ('rect') or cylinder ('cyl' -> w is diameter) body feature."""
    sk = mk_sketch(ctx, body, "Sk_" + tag, plane, z)
    if kind == "rect":
        add_rect(ctx, sk, tag, cx, cy, w, h)
    else:
        add_circles(ctx, sk, tag, [(cx, cy)], w)
    return pad(ctx, body, sk, length, "Pad_" + tag, mid=mid)


# ---- assembly --------------------------------------------------------------------
def make_link(ctx, asm, body, label, pos=(0, 0, 0), rot_z=0.0, exprs=None, rot=None):
    lk = ctx.doc.addObject("App::Link", "L_" + label)
    lk.LinkedObject = body
    if any(o.Label == label for o in ctx.doc.Objects):
        label = label + "_inst"
    lk.Label = label
    r = rot if rot is not None else Rotation(Vector(0, 0, 1), rot_z)
    px = [ctx.ex(v) for v in pos]
    lk.Placement = Placement(Vector(px[0][0], px[1][0], px[2][0]), r)
    for axis, (n, e) in zip("xyz", px):
        if e:
            lk.setExpression("Placement.Base." + axis, e)
    asm.addObject(lk)
    return lk



import math as _m


def add_hex(ctx, sk, tag, cx, cy, af, rot_deg=0.0):
    """Regular hexagon (nut pocket); af = across-flats expression; vertices dimensioned from origin."""
    R = 0.57735027
    verts = []
    for k in range(6):
        a = _m.radians(rot_deg + 60 * k)
        verts.append(("(%s)+(%s)*%.8f" % (cx, af, R * _m.cos(a)), "(%s)+(%s)*%.8f" % (cy, af, R * _m.sin(a))))
    return add_polygon(ctx, sk, tag, verts)


def sketch_report(ctx):
    rep = []
    for o in ctx.doc.Objects:
        if o.TypeId == "Sketcher::SketchObject":
            try:
                st = o.solve()
            except Exception:
                st = -99
            fc = bool(getattr(o, "FullyConstrained", False))
            rep.append(dict(sketch=o.Name, solver=st, fully_constrained=fc, geometry=o.GeometryCount, constraints=o.ConstraintCount))
    return rep


def solid_report(body):
    sh = body.Shape
    return dict(valid=bool(sh.isValid()), solids=len(sh.Solids), volume_mm3=round(sh.Volume, 3),
                bbox=[round(v, 3) for v in (sh.BoundBox.XMin, sh.BoundBox.YMin, sh.BoundBox.ZMin, sh.BoundBox.XMax, sh.BoundBox.YMax, sh.BoundBox.ZMax)])


def save_part(ctx, body, fname, extra=None):
    """Recompute, validate, save native file into parts/, STEP into step/, STL into stl/ (printed only if flagged)."""
    import json
    ctx.doc.recompute()
    bad = report_errors(ctx.doc)
    info = dict(file=fname, errors=bad, sketches=sketch_report(ctx), solid=solid_report(body))
    if extra:
        info.update(extra)
    os.makedirs(ROOT + "/parts", exist_ok=True)
    fn = "%s/parts/%s.FCStd" % (ROOT, fname)
    ctx.doc.saveAs(fn)
    import Import
    os.makedirs(ROOT + "/step", exist_ok=True)
    Import.export([body], "%s/step/%s.step" % (ROOT, fname))
    os.makedirs(ROOT + "/docs/build_logs", exist_ok=True)
    json.dump(info, open("%s/docs/build_logs/%s.json" % (ROOT, fname), "w"), indent=1)
    print("SAVED", fname, info["solid"], "errors:", bad, "sketch-unconstrained:", [s["sketch"] for s in info["sketches"] if not s["fully_constrained"]])
    return info


def export_stl(body, fname, sub=""):
    import Mesh, MeshPart
    os.makedirs(ROOT + "/stl" + sub, exist_ok=True)
    m = MeshPart.meshFromShape(Shape=body.Shape, LinearDeflection=0.03, AngularDeflection=0.2)
    fn = "%s/stl%s/%s.stl" % (ROOT, sub, fname)
    m.write(fn)
    return fn, bool(m.isSolid())


def report_errors(doc):
    bad = []
    for o in doc.Objects:
        st = o.State
        if "Invalid" in st or "Error" in " ".join(st) or not o.isValid():
            bad.append((o.Name, list(st)))
    return bad
