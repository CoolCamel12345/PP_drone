"""Concept B CAD - part builders. Each build_* returns (ctx, body, fname, extra). All dims are Params-bound."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cb_helpers import *
from cb_params import PARAMS

K = "0.70710678"
HEXAF = lambda nut: "(%s_nut_af+nut_clear)" % nut   # nut pocket across flats


def newctx(name):
    return Ctx(name, PARAMS)


def octa(hx, hy, c):
    a = "(%s-(%s))" % (hy, c)
    b = "(%s-(%s))" % (hx, c)
    return [(hx, "-" + a), (hx, a), (b, hy), ("-" + b, hy), ("-" + hx, a), ("-" + hx, "-" + a),
            ("-" + b, "-" + hy), (b, "-" + hy)]


def sgn(s):
    return "" if s > 0 else "-"


def arm_bolt_pts():
    pts = []
    for sx in (1, -1):
        for sy in (1, -1):
            for r in ("clamp_r1", "clamp_r2"):
                pts.append((sgn(sx) + r + "*" + K, sgn(sy) + r + "*" + K))
    return pts


def four(x, y):
    return [(sgn(a) + "(" + x + ")", sgn(b) + "(" + y + ")") for a in (1, -1) for b in (1, -1)]



# ---- LW honeycomb plates ------------------------------------------------------------------------
HC_TOP = dict(af=5.0, rib=1.6, rim=2.5, rf=0.7)
HC = dict(af=6.0, rib=1.8, rim=2.5, rf=0.8)     # hole across-flats, rib, outer border width, hole corner fillet radius (mm)
PL = dict(L2=41.0, W2=29.0, ch=12.0)


def _dseg(px, py, ax, ay, bx, by):
    import math
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def honeycomb_cells(circles=(), rects=(), segs=(), ring=None, hc=None):
    """Centres of flat-top hexagonal holes that stay clear of the outline border and of every keep-out.
    circles (x, y, keepout_radius); rects (cx, cy, hx, hy); segs (ax, ay, bx, by, keepout_radius);
    ring (half_size, inner_margin, outer_margin) keeps a solid band around a square footprint."""
    import math
    hc = hc or HC
    af, rib, rim = hc["af"], hc["rib"], hc["rim"]
    Rh = af / math.sqrt(3); afc = af + rib; rc = afc / math.sqrt(3); dx = 1.5 * rc; m = 0.0
    out = []
    for k in range(-9, 10):
        x = k * dx
        for j in range(-6, 7):
            y = j * afc + (afc / 2 if k % 2 else 0.0)
            if abs(x) > PL["L2"] - rim - Rh or abs(y) > PL["W2"] - rim - af / 2: continue
            if abs(x) + abs(y) > PL["L2"] + PL["W2"] - PL["ch"] - (rim + Rh) * math.sqrt(2): continue
            ok = True
            for cx, cy, r in circles:
                if math.hypot(x - cx, y - cy) < r + Rh + m: ok = False
            for cx, cy, hx, hy in rects:
                if abs(x - cx) < hx + Rh + m and abs(y - cy) < hy + Rh + m: ok = False
            for ax, ay, bx, by, r in segs:
                if _dseg(x, y, ax, ay, bx, by) < r + Rh + m: ok = False
            if ring:
                hh, mi, mo = ring; c = max(abs(x), abs(y))
                if not (c + Rh + m <= hh - mi or c - Rh - m >= hh + mo): ok = False
            if ok: out.append((round(x, 3), round(y, 3)))
    return out


def add_rounded_hexes(sk, cells, hc=None):
    """Flat-top hexagonal holes with filleted corners (6 lines + 6 arcs each). Geometry only, no dimensional constraints."""
    import math, Part
    from FreeCAD import Vector as V
    hc = hc or HC
    Rh = hc["af"] / math.sqrt(3); rf = hc["rf"]
    t = rf / math.sqrt(3)            # tangent length from the vertex (120 deg interior angle)
    cd = rf / math.sin(math.radians(60))
    for (cx, cy) in cells:
        arcs, pts = [], []
        for k in range(6):
            ph = math.radians(60 * k)
            c = V(cx + (Rh - cd) * math.cos(ph), cy + (Rh - cd) * math.sin(ph), 0)
            arcs.append(Part.ArcOfCircle(Part.Circle(c, V(0, 0, 1), rf), ph - math.radians(30), ph + math.radians(30)))
        for k in range(6):
            sk.addGeometry(arcs[k], False)
        for k in range(6):
            a, b = arcs[k], arcs[(k + 1) % 6]
            sk.addGeometry(Part.LineSegment(a.EndPoint, b.StartPoint), False)


# ---- LW honeycomb v2: full lattice clipped to the plate (half / quarter cells at the border and round keep-outs) ----
HC2_BOT = dict(af=6.0, rib=1.6, rim=1.2, rf=0.7, min_area=8.0)
HC2_TRAY = dict(af=6.0, rib=1.6, rim=1.2, rf=0.7, min_area=8.0)
HC2_TOP = dict(af=5.0, rib=1.4, rim=1.2, rf=0.6, min_area=6.0)


def _face_poly(pts):
    import Part
    from FreeCAD import Vector as V
    pts = [V(x, y, 0) for x, y in pts]
    return Part.Face(Part.makePolygon(pts + [pts[0]]))


def _face_circle(cx, cy, r):
    import Part
    from FreeCAD import Vector as V
    return Part.Face(Part.Wire(Part.makeCircle(r, V(cx, cy, 0))))


def _face_capsule(ax, ay, bx, by, r):
    import math
    dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); nx, ny = -dy / L * r, dx / L * r
    f = _face_poly([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)])
    return f.fuse(_face_circle(ax, ay, r)).fuse(_face_circle(bx, by, r))


def honeycomb_faces(blocked, hc, base=None):
    """Hole faces: flat-top hexagon lattice intersected with (octagon outline inset by rim) minus blocked faces, corners rounded."""
    import math, Part
    af, rib, rim, rf = hc["af"], hc["rib"], hc["rim"], hc["rf"]
    X, Y = 41.0 - rim, 29.0 - rim; D = 58.0 - rim * math.sqrt(2); a = D - X; b = D - Y
    allowed = base if base is not None else _face_poly([(X, -a), (X, a), (b, Y), (-b, Y), (-X, a), (-X, -a), (-b, -Y), (b, -Y)])
    for f in blocked:
        allowed = allowed.cut(f)
    afc = af + rib; rc = afc / math.sqrt(3); dx = 1.5 * rc; Rh = af / math.sqrt(3)
    out = []
    for k in range(-12, 13):
        for j in range(-8, 9):
            cx = k * dx; cy = j * afc + (afc / 2 if k % 2 else 0.0)
            if abs(cx) > 44 or abs(cy) > 32: continue
            hexf = _face_poly([(cx + Rh * math.cos(math.radians(60 * i)), cy + Rh * math.sin(math.radians(60 * i))) for i in range(6)])
            piece = hexf.common(allowed)
            for f in piece.Faces:
                if f.Area < hc["min_area"]: continue
                gf = []
                try:
                    inner = f.makeOffset2D(-rf, 0, False)
                    for w in inner.Wires:
                        fi = Part.Face(w)
                        if fi.Area < 0.3: continue
                        for w2 in fi.makeOffset2D(rf, 0, False).Wires:
                            fo = Part.Face(w2)
                            if fo.Area >= hc["min_area"] * 0.6: gf.append(fo)
                except Exception:
                    gf = []
                out.extend(gf)
    return out


def add_face_edges(sk, faces):
    import math, Part
    from FreeCAD import Vector as V
    n = 0
    for f in faces:
        for e in f.OuterWire.Edges:
            c = e.Curve
            if isinstance(c, Part.Line):
                sk.addGeometry(Part.LineSegment(e.Vertexes[0].Point, e.Vertexes[-1].Point), False)
            elif isinstance(c, Part.Circle):
                p0, p1, pm = e.valueAt(e.FirstParameter), e.valueAt(e.LastParameter), e.valueAt((e.FirstParameter + e.LastParameter) / 2)
                arc = Part.ArcOfCircle(V(p0.x, p0.y, 0), V(pm.x, pm.y, 0), V(p1.x, p1.y, 0))
                sk.addGeometry(arc, False)
            else:
                pts = e.discretize(8)
                for i in range(len(pts) - 1): sk.addGeometry(Part.LineSegment(V(pts[i].x, pts[i].y, 0), V(pts[i + 1].x, pts[i + 1].y, 0)), False)
            n += 1
    return n


# ------------------------------------------------------------------ CB01 bottom plate
def build_bottom_plate():
    ctx = newctx("CB01_BottomPlate")
    b = make_body(ctx, "BottomPlate", "CB01_BottomPlate")
    sk = mk_sketch(ctx, b, "Sk_outline")
    add_polygon(ctx, sk, "out", octa("plate_L/2", "plate_W/2", "plate_chamf"))
    pad(ctx, b, sk, "plate_t", "Pad_plate")
    sk = mk_sketch(ctx, b, "Sk_spacer_bosses", z="plate_t")
    add_circles(ctx, sk, "boss", four("boss_x", "boss_y"), "boss_od")
    pad(ctx, b, sk, "arm_t", "Pad_spacer_bosses")
    sk = mk_sketch(ctx, b, "Sk_clamp_holes", z="plate_t+arm_t")
    add_circles(ctx, sk, "clamp", arm_bolt_pts(), "m3_clear_d")
    add_circles(ctx, sk, "boss", four("boss_x", "boss_y"), "m3_clear_d")
    add_circles(ctx, sk, "tray", four("tray_post_x", "tray_post_y"), "m3_clear_d")
    pocket(ctx, b, sk, "Pocket_clamp_boss_tray_holes")
    sk = mk_sketch(ctx, b, "Sk_lead_window", z="plate_t")
    add_rect(ctx, sk, "lead", "lead_win_x", 0, "lead_win_L", "lead_win_W")
    pocket(ctx, b, sk, "Pocket_battery_lead_window", length="plate_t")
    sk = mk_sketch(ctx, b, "Sk_boss_nutpockets")
    for i, (x, y) in enumerate(four("boss_x", "boss_y")):
        add_hex(ctx, sk, "nut%d" % i, x, y, HEXAF("m3"), 30)
    pocket(ctx, b, sk, "Pocket_boss_nut_traps", length="pocket_depth_proud", reverse=True)
    # LW honeycomb v2: clipped lattice; solid rings round bolts, diagonal clamp/strut bands, lead-window surround
    blocked = [_face_circle(sx * 28.0, sy * 9.0, 4.5) for sx in (1, -1) for sy in (1, -1)] + [_face_circle(sx * 36.4, sy * 9.0, 3.8) for sx in (1, -1) for sy in (1, -1)]
    blocked += [_face_capsule(sx * 25 * 0.70710678, sy * 25 * 0.70710678, sx * 42 * 0.70710678, sy * 42 * 0.70710678, 5.5) for sx in (1, -1) for sy in (1, -1)]
    blocked += [_face_poly([(-25 - 8.5, -5.0), (-25 + 8.5, -5.0), (-25 + 8.5, 5.0), (-25 - 8.5, 5.0)])]
    faces = honeycomb_faces(blocked, HC2_BOT)
    sk = mk_sketch(ctx, b, "Sk_honeycomb", z="plate_t")
    print("BOT hole pieces", len(faces), "edges", add_face_edges(sk, faces))
    pocket(ctx, b, sk, "Pocket_honeycomb_LW", length="plate_t")
    return ctx, b, "CB01_BottomPlate", {}


# ------------------------------------------------------------------ CB02 top plate
def build_top_plate():
    ctx = newctx("CB02_TopPlate")
    b = make_body(ctx, "TopPlate", "CB02_TopPlate")
    sk = mk_sketch(ctx, b, "Sk_outline")
    add_polygon(ctx, sk, "out", octa("plate_L/2", "plate_W/2", "plate_chamf"))
    pad(ctx, b, sk, "plate_t", "Pad_plate")
    sk = mk_sketch(ctx, b, "Sk_holes", z="plate_t")
    add_circles(ctx, sk, "clamp", arm_bolt_pts(), "m3_clear_d")
    add_circles(ctx, sk, "boss", four("boss_x", "boss_y"), "m3_clear_d")
    add_circles(ctx, sk, "lug", [("hatch_lug_x", 0), ("-hatch_lug_x", 0)], "m3_clear_d")
    add_circles(ctx, sk, "tray_acc", four("tray_post_x", "tray_post_y"), "tray_access_d")
    pocket(ctx, b, sk, "Pocket_clamp_boss_lug_trayaccess_holes")
    sk = mk_sketch(ctx, b, "Sk_cable_window", z="plate_t")
    add_rect(ctx, sk, "win", 0, 0, "fc_window", "fc_window")
    pocket(ctx, b, sk, "Pocket_cable_window", length="plate_t")
    sk = mk_sketch(ctx, b, "Sk_fc_posts", z="plate_t")
    add_circles(ctx, sk, "post", four("fc_post_xy", "fc_post_xy"), "fc_post_d")
    pad(ctx, b, sk, "fc_post_h", "Pad_fc_posts")
    sk = mk_sketch(ctx, b, "Sk_fc_holes", z="plate_t+fc_post_h")
    add_circles(ctx, sk, "fch", four("fc_post_xy", "fc_post_xy"), "m2_clear_d")
    pocket(ctx, b, sk, "Pocket_fc_holes", length="fc_post_h")
    sk = mk_sketch(ctx, b, "Sk_fc_nuttraps", z="plate_t+fc_post_h")
    for i, (x, y) in enumerate(four("fc_post_xy", "fc_post_xy")):
        add_hex(ctx, sk, "n%d" % i, x, y, HEXAF("m2"), 30)
    pocket(ctx, b, sk, "Pocket_fc_nut_traps", length="m2_nut_t")
    sk = mk_sketch(ctx, b, "Sk_lug_nutpockets")
    for i, x in enumerate(("hatch_lug_x", "-hatch_lug_x")):
        add_hex(ctx, sk, "ln%d" % i, x, 0, HEXAF("m3"), 30)
    pocket(ctx, b, sk, "Pocket_lug_nut_traps", length="pocket_depth_proud", reverse=True)
    # LW honeycomb v2: clipped lattice; solid rings round bolts/lugs/FC posts, clamp bands, hatch wall band, cable window surround
    blocked = [_face_circle(sx * 28.0, sy * 9.0, 3.8) for sx in (1, -1) for sy in (1, -1)] + [_face_circle(sx * 36.4, sy * 9.0, 4.5) for sx in (1, -1) for sy in (1, -1)]
    blocked += [_face_circle(sx * 24.0, 0.0, 4.5) for sx in (1, -1)] + [_face_circle(sx * 13.0, sy * 13.0, 4.5) for sx in (1, -1) for sy in (1, -1)]
    blocked += [_face_capsule(sx * 25 * 0.70710678, sy * 25 * 0.70710678, sx * 42 * 0.70710678, sy * 42 * 0.70710678, 5.5) for sx in (1, -1) for sy in (1, -1)]
    blocked += [_face_poly([(-10.5, -10.5), (10.5, -10.5), (10.5, 10.5), (-10.5, 10.5)])]
    band = _face_poly([(-20.4, -20.4), (20.4, -20.4), (20.4, 20.4), (-20.4, 20.4)]).cut(_face_poly([(-17.2, -17.2), (17.2, -17.2), (17.2, 17.2), (-17.2, 17.2)]))
    blocked += [band]
    faces = honeycomb_faces(blocked, HC2_TOP)
    sk = mk_sketch(ctx, b, "Sk_honeycomb", z="plate_t")
    print("TOP hole pieces", len(faces), "edges", add_face_edges(sk, faces))
    pocket(ctx, b, sk, "Pocket_honeycomb_LW", length="plate_t")
    return ctx, b, "CB02_TopPlate", {}


# ------------------------------------------------------------------ CB03 hatch
def build_hatch():
    ctx = newctx("CB03_Hatch")
    b = make_body(ctx, "Hatch", "CB03_Hatch")
    sk = mk_sketch(ctx, b, "Sk_outer")
    add_polygon(ctx, sk, "out", octa("hatch_half", "hatch_half", "hatch_chamf"))
    pad(ctx, b, sk, "hatch_h", "Pad_shell")
    sk = mk_sketch(ctx, b, "Sk_cavity")
    add_polygon(ctx, sk, "cav", octa("(hatch_half-hatch_wall)", "(hatch_half-hatch_wall)", "hatch_cav_chamf"))
    pocket(ctx, b, sk, "Pocket_cavity", length="hatch_h-hatch_wall", reverse=True)
    sk = mk_sketch(ctx, b, "Sk_lugs")
    for i, s in enumerate((1, -1)):
        add_rect(ctx, sk, "lug%d" % i, sgn(s) + "(hatch_half-1+hatch_lug_x+5)/2", 0,
                 "hatch_lug_x+5-hatch_half+1", "lug_w")
    pad(ctx, b, sk, "lug_t", "Pad_lugs")
    sk = mk_sketch(ctx, b, "Sk_lug_holes", z="lug_t")
    add_circles(ctx, sk, "lh", [("hatch_lug_x", 0), ("-hatch_lug_x", 0)], "m3_clear_d")
    pocket(ctx, b, sk, "Pocket_lug_holes", length="lug_t")
    sk = mk_sketch(ctx, b, "Sk_sensor_pad", z="hatch_h")
    add_rect(ctx, sk, "spad", 0, 0, "sens_pad", "sens_pad")
    pad(ctx, b, sk, "sens_pad_h", "Pad_sensor_pad_PROVISION")
    sk = mk_sketch(ctx, b, "Sk_sensor_pilots", z="hatch_h+sens_pad_h")
    q = "sens_pattern/2"
    add_circles(ctx, sk, "sp", four(q, q), "sens_pilot_d")
    pocket(ctx, b, sk, "Pocket_sensor_pilots_PROVISION", length="sens_pilot_depth")
    sk = mk_sketch(ctx, b, "Sk_side_vents", plane="XZ")
    for k, xv in enumerate(("-8", "0", "8")):
        add_rect(ctx, sk, "vent%d" % k, xv, "(lug_t+2+hatch_h-hatch_wall-2)/2", 2.4, "hatch_h-hatch_wall-2-lug_t-2")
    pocket(ctx, b, sk, "Pocket_side_vents", length="hatch_half+1", mid=True)
    sk = mk_sketch(ctx, b, "Sk_antenna_port", plane="YZ", z="-(hatch_half-hatch_wall/2)")
    add_circles(ctx, sk, "ant", [(0, "(hatch_h-hatch_wall)/2+1")], "ant_d")
    pocket(ctx, b, sk, "Pocket_antenna_port_PROVISION", length="hatch_wall*2", mid=True)
    return ctx, b, "CB03_Hatch", {}


# ------------------------------------------------------------------ CB04 arm
def build_arm():
    import math
    ctx = newctx("CB04_Arm")
    b = make_body(ctx, "Arm", "CB04_Arm")
    # LW: plan outline with cosine-blended concave taper (thick root -> thin neck under the motor -> regained boss at the cassette bolt)
    r0, r1, r2, r3 = 16.0, 50.0, 66.04, 77.0      # root start, taper start, neck, boss regained (mm)
    hw0, hwn, hwb = 7.5, 5.0, 6.0
    end, ch = 85.04, 3.0
    def blend(ra, rb, ha, hb, n):
        return [(ra + (rb - ra) * k / n, ha + (hb - ha) * (1 - math.cos(math.pi * k / n)) / 2) for k in range(1, n + 1)]
    up = [(r0, hw0), (r1, hw0)] + blend(r1, r2, hw0, hwn, 8) + blend(r2, r3, hwn, hwb, 5) + [(end - ch, hwb), (end, hwb - ch)]
    low = [(r, -h) for (r, h) in reversed(up)]
    pts = [(round(r, 3), round(h, 3)) for r, h in up + low]
    sk = mk_sketch(ctx, b, "Sk_plan")
    add_polygon(ctx, sk, "arm", pts)
    pad(ctx, b, sk, "arm_t", "Pad_arm")
    sk = mk_sketch(ctx, b, "Sk_holes", z="arm_t")
    add_circles(ctx, sk, "clamp", [("clamp_r1", 0), ("clamp_r2", 0)], "m3_clear_d")
    add_circles(ctx, sk, "cass", [("motor_r-cass_bolt_sp/2", 0), ("motor_r+cass_bolt_sp/2", 0)], "m3_clear_d")
    pocket(ctx, b, sk, "Pocket_clamp_cassette_holes")
    sk = mk_sketch(ctx, b, "Sk_cass_nuttraps")
    for i, x in enumerate(("motor_r-cass_bolt_sp/2", "motor_r+cass_bolt_sp/2")):
        add_hex(ctx, sk, "cn%d" % i, x, 0, HEXAF("m3"), 30)
    pocket(ctx, b, sk, "Pocket_cassette_nut_traps", length="m3_nut_t", reverse=True)
    # I-section channels: both sides of the web, between the flanges (open at the sides; lead runs in the +y channel)
    sk = mk_sketch(ctx, b, "Sk_I_channels", z="arm_fl_t")
    cx = "(arm_ch_r0+arm_ch_r1)/2"
    add_rect(ctx, sk, "chP", cx, "(arm_web_w/2+14)/2", "arm_ch_r1-arm_ch_r0", "14-arm_web_w/2")
    add_rect(ctx, sk, "chN", cx, "-(arm_web_w/2+14)/2", "arm_ch_r1-arm_ch_r0", "14-arm_web_w/2")
    pocket(ctx, b, sk, "Pocket_I_beam_channels", length="arm_t-2*arm_fl_t", reverse=True)
    sk = mk_sketch(ctx, b, "Sk_wire_groove", z="arm_t")
    add_rect(ctx, sk, "groove", "(arm_r0-1+arm_ch_r0+0.5)/2", "groove_y", "arm_ch_r0-arm_r0+1.5", "groove_w")
    pocket(ctx, b, sk, "Pocket_motor_lead_groove", length="groove_d")
    sk = mk_sketch(ctx, b, "Sk_lead_pocket", z="arm_t")
    add_circles(ctx, sk, "lp", [("motor_r", 0)], "bore_d")
    pocket(ctx, b, sk, "Pocket_lead_pocket_under_bore", length="groove_d")
    sk = mk_sketch(ctx, b, "Sk_tie_slot", z="arm_t")
    add_rect(ctx, sk, "tie", "tie_u", "-groove_y", "tie_L", "tie_W")
    pocket(ctx, b, sk, "Pocket_cable_tie_slot", length="arm_t")
    return ctx, b, "CB04_Arm", {}


# ------------------------------------------------------------------ CB05 cassette
def build_cassette():
    import math
    ctx = newctx("CB05_MotorCassette")
    b = make_body(ctx, "MotorCassette", "CB05_MotorCassette")
    sk = mk_sketch(ctx, b, "Sk_base")
    add_polygon(ctx, sk, "base", octa("cass_L/2", "cass_W/2", "cass_chamf"))
    pad(ctx, b, sk, "cass_t", "Pad_base")
    sk = mk_sketch(ctx, b, "Sk_boss", z="cass_t")
    add_circles(ctx, sk, "boss", [(0, 0)], "boss_d")
    pad(ctx, b, sk, "boss_h", "Pad_motor_seat_boss")
    def slot(r0, r1, w, ang):
        c_, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang)); h = w / 2
        pts = [(r0, -h), (r1, -h), (r1, h), (r0, h)]
        return [(round(x * c_ - y * s_, 4), round(x * s_ + y * c_, 4)) for x, y in pts]
    # LW: four radial slots on the 45 degree diagonals, r = 4.5 (9 mm bolt circle) to 6.364 (9 x 9 square corner): covers both patterns
    sk = mk_sketch(ctx, b, "Sk_bore_m2_slots", z="cass_t+boss_h")
    add_circles(ctx, sk, "bore", [(0, 0)], "bore_d")
    for i, ang in enumerate((45, 135, 225, 315)):
        add_polygon(ctx, sk, "slot%d" % i, slot(3.4, 7.464, 2.2, ang))
    add_circles(ctx, sk, "m3", [("-cass_bolt_sp/2", 0), ("cass_bolt_sp/2", 0)], "m3_clear_d")
    pocket(ctx, b, sk, "Pocket_bore_m2_slots_m3_holes")
    sk = mk_sketch(ctx, b, "Sk_m2_counterbore_slots")
    for i, ang in enumerate((45, 135, 225, 315)):
        add_polygon(ctx, sk, "cbs%d" % i, slot(2.4, 8.464, 4.2, ang))
    pocket(ctx, b, sk, "Pocket_m2_counterbore_slots", length="m2_cb_depth", reverse=True)
    return ctx, b, "CB05_MotorCassette", {}


# ------------------------------------------------------------------ CB06 arm clamp plate
def build_clamp_plate():
    ctx = newctx("CB06_ArmClampPlate")
    b = make_body(ctx, "ArmClampPlate", "CB06_ArmClampPlate")
    sk = mk_sketch(ctx, b, "Sk_outline")
    add_polygon(ctx, sk, "out", octa("clamp_plate_L/2", "clamp_plate_W/2", 1.5))
    pad(ctx, b, sk, "clamp_plate_t", "Pad_plate")
    sk = mk_sketch(ctx, b, "Sk_holes", z="clamp_plate_t")
    h = "(clamp_r2-clamp_r1)/2"
    add_circles(ctx, sk, "h", [(h, 0), ("-" + h, 0)], "m3_clear_d")
    pocket(ctx, b, sk, "Pocket_bolt_holes")
    return ctx, b, "CB06_ArmClampPlate", {}


# ------------------------------------------------------------------ CB07 landing strut
def build_strut():
    ctx = newctx("CB07_LandingStrut")
    b = make_body(ctx, "LandingStrut", "CB07_LandingStrut")
    sk = mk_sketch(ctx, b, "Sk_side_profile", plane="XZ")
    zt = "(strut_H-flange_t/2)"
    add_polygon(ctx, sk, "leg", [
        ("strut_run-foot_L/2", 0), ("strut_run+foot_L/2", 0), ("strut_run+foot_L/2", "foot_t"),
        ("strut_run+strut_leg_t/2", "foot_t"), ("leg_top_x+strut_leg_t/2", zt), ("leg_top_x-strut_leg_t/2", zt),
        ("strut_run-strut_leg_t/2", "foot_t"), ("strut_run-foot_L/2", "foot_t")])
    pad(ctx, b, sk, "strut_leg_w", "Pad_leg_and_foot", mid=True)
    sk = mk_sketch(ctx, b, "Sk_flange", z="strut_H-flange_t")
    add_rect(ctx, sk, "fl", "(flange_out-flange_in)/2", 0, "flange_in+flange_out", "flange_W")
    pad(ctx, b, sk, "flange_t", "Pad_flange")
    h = "(clamp_r2-clamp_r1)/2"
    sk = mk_sketch(ctx, b, "Sk_flange_holes", z="strut_H")
    add_circles(ctx, sk, "fh", [(h, 0), ("-" + h, 0)], "m3_clear_d")
    pocket(ctx, b, sk, "Pocket_flange_holes", length="flange_t")
    sk = mk_sketch(ctx, b, "Sk_flange_nuttraps", z="strut_H-flange_t")
    for i, x in enumerate((h, "-" + h)):
        add_hex(ctx, sk, "fn%d" % i, x, 0, HEXAF("m3"), 30)
    pocket(ctx, b, sk, "Pocket_flange_nut_traps", length="m3_nut_t-0.4", reverse=True)
    sk = mk_sketch(ctx, b, "Sk_foot_pad")
    add_rect(ctx, sk, "fp", "strut_run", 0, "foot_L", "foot_W")
    pad(ctx, b, sk, "foot_t", "Pad_foot_pad_LW")
    return ctx, b, "CB07_LandingStrut", {}


# ------------------------------------------------------------------ CB08 skid
def build_skid():
    ctx = newctx("CB08_Skid")
    b = make_body(ctx, "Skid", "CB08_Skid")
    sk = mk_sketch(ctx, b, "Sk_plan")
    add_polygon(ctx, sk, "sk", octa("skid_L/2", "skid_w/2", 3))
    pad(ctx, b, sk, "skid_t", "Pad_skid")
    sk = mk_sketch(ctx, b, "Sk_holes", z="skid_t")
    add_circles(ctx, sk, "h", [("skid_foot_x", 0), ("-skid_foot_x", 0)], "m3_clear_d")
    pocket(ctx, b, sk, "Pocket_foot_screw_holes", length="skid_t")
    sk = mk_sketch(ctx, b, "Sk_cbores")
    add_circles(ctx, sk, "cb", [("skid_foot_x", 0), ("-skid_foot_x", 0)], "m3_head_d+0.6")
    pocket(ctx, b, sk, "Pocket_screw_counterbores", length="m3_head_k+0.4", reverse=True)
    return ctx, b, "CB08_Skid", {}


# ------------------------------------------------------------------ CB09 battery tray
def build_tray():
    ctx = newctx("CB09_BatteryTray")
    b = make_body(ctx, "BatteryTray", "CB09_BatteryTray")
    wo = "(tray_in_L+2*tray_wall)"
    wi = "(tray_in_W+2*tray_wall)"
    sk = mk_sketch(ctx, b, "Sk_floor")
    add_rect(ctx, sk, "fl", 0, 0, wo, wi)
    pad(ctx, b, sk, "tray_floor_t", "Pad_floor")
    ey = "(tray_in_W/2+tray_wall+0.5+strap_slot_t+1.5)"
    sk = mk_sketch(ctx, b, "Sk_strap_ears")
    add_rect(ctx, sk, "earA", "strap_x", 0, "strap_w+3", "2*" + ey)
    add_rect(ctx, sk, "earB", "-strap_x", 0, "strap_w+3", "2*" + ey)
    pad(ctx, b, sk, "tray_floor_t", "Pad_strap_ears")
    sk = mk_sketch(ctx, b, "Sk_posts")
    add_circles(ctx, sk, "post", four("tray_post_x", "tray_post_y"), "tray_post_d")
    pad(ctx, b, sk, "tray_H", "Pad_posts")
    sk = mk_sketch(ctx, b, "Sk_walls", z="tray_floor_t")
    add_rect(ctx, sk, "wout", 0, 0, wo, wi)
    add_rect(ctx, sk, "win", 0, 0, "tray_in_L", "tray_in_W")
    pad(ctx, b, sk, "tray_wall_h", "Pad_walls")
    sy = "(tray_in_W/2+tray_wall+0.5+strap_slot_t/2)"
    sk = mk_sketch(ctx, b, "Sk_strap_slots", z="tray_floor_t")
    for i, (x, y) in enumerate((("strap_x", sy), ("strap_x", "-" + sy), ("-strap_x", sy), ("-strap_x", "-" + sy))):
        add_rect(ctx, sk, "ss%d" % i, x, y, "strap_w", "strap_slot_t")
    pocket(ctx, b, sk, "Pocket_strap_slots", length="tray_floor_t")
    sk = mk_sketch(ctx, b, "Sk_lead_notch", plane="YZ", z="-(tray_in_L/2+tray_wall/2)")
    add_rect(ctx, sk, "notch", 0, "tray_floor_t+tray_wall_h/2", "tray_lead_w", "tray_wall_h")
    pocket(ctx, b, sk, "Pocket_battery_lead_notch", length="tray_wall*2", mid=True)
    sk = mk_sketch(ctx, b, "Sk_post_holes", z="tray_H")
    add_circles(ctx, sk, "ph", four("tray_post_x", "tray_post_y"), "m3_clear_d")
    pocket(ctx, b, sk, "Pocket_post_screw_holes", length="m3_nut_t+1.6")
    sk = mk_sketch(ctx, b, "Sk_post_nuttraps", z="tray_H")
    for i, (x, y) in enumerate(four("tray_post_x", "tray_post_y")):
        add_hex(ctx, sk, "pn%d" % i, x, y, HEXAF("m3"), 30)
    pocket(ctx, b, sk, "Pocket_post_nut_traps", length="m3_nut_t")
    # LW honeycomb v2 floor: clipped lattice inside the wall footprint, solid rim, solid post feet and strap-ear zones
    hl, hw = 32.5 - 1.2, 14.5 - 1.2          # inner cavity half-sizes less the border
    base = _face_poly([(hl, -hw), (hl, hw), (-hl, hw), (-hl, -hw)])
    blocked = [_face_circle(sx * 36.4, sy * 9.0, 5.1) for sx in (1, -1) for sy in (1, -1)]
    faces = honeycomb_faces(blocked, HC2_TRAY, base)
    sk = mk_sketch(ctx, b, "Sk_honeycomb_floor", z="tray_floor_t")
    print("TRAY hole pieces", len(faces), "edges", add_face_edges(sk, faces))
    pocket(ctx, b, sk, "Pocket_honeycomb_floor_LW", length="tray_floor_t")
    sk = mk_sketch(ctx, b, "Sk_post_bores")
    add_circles(ctx, sk, "pb", four("tray_post_x", "tray_post_y"), "tray_post_d-2*tray_post_wall")
    pocket(ctx, b, sk, "Pocket_hollow_posts_LW", length="tray_H-m3_nut_t-1.6-1.5", reverse=True)
    return ctx, b, "CB09_BatteryTray", {}



def build_strap():
    ctx = newctx("PH07_Strap")
    b = make_body(ctx, "Strap", "PH07_Strap")
    sy = "(tray_in_W/2+tray_wall+0.5+strap_slot_t/2)"
    yo = "(" + sy + "+strap_t/2)"; yi = "(" + sy + "-strap_t/2)"
    zt = "(tray_floor_t+batt_clear_z+battery_H)"
    sk = mk_sketch(ctx, b, "Sk_strap_loop", plane="YZ")
    add_polygon(ctx, sk, "so", [("-" + yo, "-strap_t"), (yo, "-strap_t"), (yo, zt + "+strap_t"), ("-" + yo, zt + "+strap_t")])
    add_polygon(ctx, sk, "si", [("-" + yi, 0), (yi, 0), (yi, zt), ("-" + yi, zt)])
    pad(ctx, b, sk, "strap_w-0.6", "Pad_strap_loop_PLACEHOLDER", mid=True)
    return ctx, b, "PH07_Strap", {}


# ================================================================== purchased placeholders
def build_motor():
    ctx = newctx("PH01_Motor_XING2_1404")
    b = make_body(ctx, "Motor", "PH01_Motor_XING2_1404")
    sk = mk_sketch(ctx, b, "Sk_body")
    add_circles(ctx, sk, "body", [(0, 0)], "motor_d")
    pad(ctx, b, sk, "motor_h", "Pad_body")
    sk = mk_sketch(ctx, b, "Sk_nub", z="motor_h")
    add_circles(ctx, sk, "nub", [(0, 0)], "motor_nub_d")
    pad(ctx, b, sk, "motor_nub_h", "Pad_bell_nub")
    sk = mk_sketch(ctx, b, "Sk_pin")
    add_circles(ctx, sk, "pin", [(0, 0)], "motor_shaft_d")
    pad(ctx, b, sk, "motor_shaft_h", "Pad_pin_base_side_UNVERIFIED", reverse=True)
    q = "motor_pattern/2*0.70710678"
    sk = mk_sketch(ctx, b, "Sk_m2_threads")
    add_circles(ctx, sk, "th", four(q, q), "motor_m2_d")
    pocket(ctx, b, sk, "Pocket_m2_threaded_holes_PLACEHOLDER_DEPTH", length="motor_thread_depth", reverse=True)
    return ctx, b, "PH01_Motor_XING2_1404", {}


def build_prop():
    ctx = newctx("PH02_Prop_Hurricane3016")
    b = make_body(ctx, "Prop", "PH02_Prop_Hurricane3016")
    sk = mk_sketch(ctx, b, "Sk_hub")
    add_circles(ctx, sk, "hub", [(0, 0)], "prop_hub_d")
    pad(ctx, b, sk, "prop_hub_t", "Pad_hub")
    sk = mk_sketch(ctx, b, "Sk_blade_envelope", z="prop_hub_t/2-prop_t/2")
    add_circles(ctx, sk, "env", [(0, 0)], "prop_d")
    add_circles(ctx, sk, "envin", [(0, 0)], "prop_hub_d-0.5")
    pad(ctx, b, sk, "prop_t", "Pad_blade_swept_envelope_PLACEHOLDER")
    sk = mk_sketch(ctx, b, "Sk_shaft_bore", z="prop_hub_t")
    add_circles(ctx, sk, "bore", [(0, 0)], "motor_shaft_d")
    pocket(ctx, b, sk, "Pocket_shaft_bore", length="prop_hub_t")
    return ctx, b, "PH02_Prop_Hurricane3016", {}


def build_battery():
    ctx = newctx("PH03_Battery_3S650")
    b = make_body(ctx, "Battery", "PH03_Battery_3S650")
    sk = mk_sketch(ctx, b, "Sk_pack")
    add_rect(ctx, sk, "pack", 0, 0, "battery_L", "battery_W")
    pad(ctx, b, sk, "battery_H", "Pad_pack")
    return ctx, b, "PH03_Battery_3S650", {}


def build_aio():
    ctx = newctx("PH04_AIO_FC_26x26")
    b = make_body(ctx, "AIO_FC", "PH04_AIO_FC_26x26")
    sk = mk_sketch(ctx, b, "Sk_board")
    add_polygon(ctx, sk, "brd", octa("fc_outline/2", "fc_outline/2", "fc_corner_chamf"))
    pad(ctx, b, sk, "fc_t", "Pad_board_OUTLINE_PLACEHOLDER")
    sk = mk_sketch(ctx, b, "Sk_envelope", z="fc_t")
    add_rect(ctx, sk, "env", 0, 0, 20, 20)
    pad(ctx, b, sk, "fc_stack_h-fc_t", "Pad_component_envelope_PLACEHOLDER")
    sk = mk_sketch(ctx, b, "Sk_holes", z="fc_t")
    add_circles(ctx, sk, "h", four("fc_pattern/2", "fc_pattern/2"), "fc_hole_d")
    pocket(ctx, b, sk, "Pocket_mount_holes", length="fc_t")
    return ctx, b, "PH04_AIO_FC_26x26", {}


def build_xt30():
    ctx = newctx("PH05_XT30_Lead")
    b = make_body(ctx, "XT30Lead", "PH05_XT30_Lead")
    sk = mk_sketch(ctx, b, "Sk_housing")
    add_rect(ctx, sk, "hs", 0, 0, "xt30_L", "xt30_W")
    pad(ctx, b, sk, "xt30_H", "Pad_housing_PLACEHOLDER")
    sk = mk_sketch(ctx, b, "Sk_wire", plane="YZ", z="xt30_L/2")
    add_circles(ctx, sk, "w", [(0, "xt30_H/2")], 2.6)
    pad(ctx, b, sk, "xt30_stub", "Pad_lead_stub_PLACEHOLDER")
    return ctx, b, "PH05_XT30_Lead", {}


def build_cap():
    ctx = newctx("PH06_Capacitor")
    b = make_body(ctx, "Capacitor", "PH06_Capacitor")
    sk = mk_sketch(ctx, b, "Sk_can")
    add_circles(ctx, sk, "can", [(0, 0)], "cap_d")
    pad(ctx, b, sk, "cap_h", "Pad_can_PLACEHOLDER")
    return ctx, b, "PH06_Capacitor", {}


# ================================================================== standard hardware (parametric)
def build_screw(size, lenparam, label):
    ctx = newctx(label)
    b = make_body(ctx, "Screw", label)
    sk = mk_sketch(ctx, b, "Sk_head")
    add_circles(ctx, sk, "head", [(0, 0)], size + "_head_d")
    pad(ctx, b, sk, size + "_head_k", "Pad_head")
    sk = mk_sketch(ctx, b, "Sk_shank")
    add_circles(ctx, sk, "shank", [(0, 0)], size + "_d")
    pad(ctx, b, sk, lenparam, "Pad_shank", reverse=True)
    return ctx, b, label, {}


def build_nut(size, label):
    ctx = newctx(label)
    b = make_body(ctx, "Nut", label)
    sk = mk_sketch(ctx, b, "Sk_hex")
    add_hex(ctx, sk, "hex", 0, 0, size + "_nut_af", 30)
    pad(ctx, b, sk, size + "_nut_t", "Pad_hex")
    sk = mk_sketch(ctx, b, "Sk_thread", z=size + "_nut_t")
    add_circles(ctx, sk, "thr", [(0, 0)], size + "_d")
    pocket(ctx, b, sk, "Pocket_thread_bore", length=size + "_nut_t")
    return ctx, b, label, {}


PRINTED = {
    "CB01_BottomPlate": build_bottom_plate, "CB02_TopPlate": build_top_plate, "CB03_Hatch": build_hatch,
    "CB04_Arm": build_arm, "CB05_MotorCassette": build_cassette, "CB06_ArmClampPlate": build_clamp_plate,
    "CB07_LandingStrut": build_strut, "CB09_BatteryTray": build_tray,
}
PURCHASED = {
    "PH01_Motor_XING2_1404": build_motor, "PH02_Prop_Hurricane3016": build_prop, "PH03_Battery_3S650": build_battery,
    "PH04_AIO_FC_26x26": build_aio, "PH05_XT30_Lead": build_xt30, "PH06_Capacitor": build_cap, "PH07_Strap": build_strap,
}
HARDWARE = {
    "HW_M3x6": lambda: build_screw("m3", "len_m3_tray", "HW_M3x6"),
    "HW_M3x8": lambda: build_screw("m3", "len_m3_hatch", "HW_M3x8"),
    "HW_M3x10": lambda: build_screw("m3", "len_m3_cass", "HW_M3x10"),
    "HW_M3x14": lambda: build_screw("m3", "len_m3_boss", "HW_M3x14"),
    "HW_M3x20": lambda: build_screw("m3", "len_m3_clamp", "HW_M3x20"),
    "HW_M2x7": lambda: build_screw("m2", "len_m2", "HW_M2x7"),
    "HW_M2x6": lambda: build_screw("m2", "len_m2_fc", "HW_M2x6"),
    "HW_M3_Nut": lambda: build_nut("m3", "HW_M3_Nut"),
    "HW_M2_Nut": lambda: build_nut("m2", "HW_M2_Nut"),
}
