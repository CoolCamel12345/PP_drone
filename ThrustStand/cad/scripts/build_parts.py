"""Build all printed parts of the thrust stand headlessly in FreeCAD. Parametric through ts_params.P.
Outputs (in ThrustStand/cad/): <part>.FCStd (with Params spreadsheet), <part>.step (assembly frame),
<part>.stl (print orientation). Also assembly.FCStd with phantom hardware, and checks.txt.
Run: PPD_SCRIPT=<this file> freecadcmd Mechanical/Concept_B_CAD_LW/scripts/_runner.py
PRELIMINARY: dimensions of purchased parts are placeholders marked [VERIFY] in ts_params.py. Untested."""
import os, sys, math
import FreeCAD as App, Part, Mesh, MeshPart
from FreeCAD import Vector as V, Placement, Rotation

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from ts_params import P

Hm = P["mast_top"]
bar_top = Hm - P["lc_bottom_below_top"] + P["lc_len"]
z_ax = bar_top + P["axis_above_bar_top"]
mh = P["mast_half"]
bar_x0 = mh; bar_x1 = mh + P["lc_t"]
plate_x0 = bar_x1; plate_x1 = plate_x0 + P["plate_t"]
fixed_holes_z = [Hm - P["lc_bottom_below_top"] + P["lc_hole_first"] + i * P["lc_hole_pitch"] for i in range(2)]
free_holes_z = [bar_top - P["lc_hole_first"] - i * P["lc_hole_pitch"] for i in range(2)]

def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def cyl_x(r, x0, x1, y, z):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))
def cyl_y(r, y0, y1, x, z):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))
def cyl_z(r, z0, z1, x, y):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))
def prism_xz(pts, y0, y1):
    """extrude polygon given in (x,z) between y0 and y1"""
    w = Part.makePolygon([V(x, y0, z) for x, z in pts] + [V(pts[0][0], y0, pts[0][1])])
    return Part.Face(w).extrude(V(0, y1 - y0, 0))
def fuse(shapes):
    s = shapes[0]
    return s.multiFuse(shapes[1:]).removeSplitter() if len(shapes) > 1 else s

# ------------------------------------------------------------------ parts
def base_mast():
    bt = P["base_t"]
    s = [box(P["base_x0"], P["base_x1"], -P["base_y"], P["base_y"], 0, bt),
         box(-mh, mh, -mh, mh, bt, Hm)]
    for gy in (-P["gusset_y"], 0.0, P["gusset_y"]):
        t = P["gusset_t"]
        s.append(prism_xz([(-mh, bt), (-mh - P["gusset_len"], bt), (-mh, bt + P["gusset_h"])], gy - t / 2, gy + t / 2))
    b = fuse(s)
    cuts = []
    # fixed-end load-cell screws: access pocket from rear face, then clearance holes through front wall
    cuts.append(box(-mh - 1, -mh + P["pocket_depth"], -P["pocket_w"] / 2, P["pocket_w"] / 2, fixed_holes_z[0] - 5, fixed_holes_z[1] + 5))
    for z in fixed_holes_z:
        cuts.append(cyl_x(P["lc_hole_d"] / 2, -mh + P["pocket_depth"] - 1, mh + 1, 0, z))
    # cross holes for guard arm bolts (M3 through the mast along y)
    for (x, dz) in [(-10, -30), (10, -30), (16, -13)]:
        cuts.append(cyl_y(P["guard_bolt_d"] / 2, -mh - 1, mh + 1, x, Hm + dz))
    # tray M3 pilot holes in base (both sides, tray fits on +y side; mirror if wanted)
    for sx in (-29, 29):
        for yy in (P["tray_y0"] + 4, P["tray_y0"] + P["tray_y"] - 4):
            cuts.append(cyl_z(1.25, bt - 6, bt + 1, sx, yy))
    # base: C-clamp edge keep-out marks are not modelled; 4 optional table screw holes
    for x in (-80, 30):
        for y in (-65, 65):
            cuts.append(cyl_z(2.75, -1, bt + 1, x, y))
    for c in cuts:
        b = b.cut(c)
    return b.removeSplitter()

def motor_plate():
    zlo = Hm + P["plate_z_lo"]; zhi = z_ax + P["plate_z_above"]; w = P["plate_w"] / 2
    b = box(plate_x0, plate_x1, -w, w, zlo, zhi)
    cuts = []
    for z in free_holes_z:   # through clearance + front recess for low-head M5
        cuts.append(cyl_x(P["lc_hole_d"] / 2, plate_x0 - 1, plate_x1 + 1, 0, z))
        cuts.append(cyl_x(P["cbore_d"] / 2, plate_x1 - P["cbore_depth"], plate_x1 + 1, 0, z))
    # recess slot joining the two counterbores
    cuts.append(box(plate_x1 - P["cbore_depth"], plate_x1 + 1, -P["cbore_d"] / 2, P["cbore_d"] / 2, free_holes_z[1], free_holes_z[0]))
    h = P["motor_pattern"] / 2
    for sy in (-h, h):
        for sz in (-h, h):
            cuts.append(cyl_x(P["motor_hole_d"] / 2, plate_x0 - 1, plate_x1 + 1, sy, z_ax + sz))
    for sy in (-P["eyelet_y"], P["eyelet_y"]):
        cuts.append(cyl_x(P["eyelet_d"] / 2, plate_x0 - 1, plate_x1 + 1, sy, z_ax))
    cuts.append(cyl_x(P["lead_hole_d"] / 2, plate_x0 - 1, plate_x1 + 1, 0, z_ax + P["lead_hole_dz"]))
    for c in cuts:
        b = b.cut(c)
    return b.removeSplitter()

def guard_frame():
    zc = z_ax; ro = P["ring_od"] / 2; ri = P["ring_id"] / 2
    x0, x1 = P["ring_x0"], P["ring_x1"]
    ring = cyl_x(ro, x0, x1, 0, zc).cut(cyl_x(ri, x0 - 1, x1 + 1, 0, zc))
    shapes = [ring]
    for sgn in (-1, 1):
        ya, yb = (P["arm_y0"], P["arm_y1"]) if sgn > 0 else (-P["arm_y1"], -P["arm_y0"])
        # horizontal arm band and vertical clamp plate against the mast side face
        shapes.append(box(P["arm_x_back"], P["arm_x_front"], ya, yb, Hm + P["arm_arm_z_lo"], Hm + P["arm_z_hi"]))
        shapes.append(box(P["arm_x_back"], mh, ya, yb, Hm + P["arm_z_lo"], Hm + P["arm_z_hi"]))
    g = fuse(shapes)
    # keep the ring bore clear where an arm pokes into it
    g = g.cut(cyl_x(ri, x0 - 1, x1 + 1, 0, zc))
    cuts = []
    for (x, dz) in [(-10, -30), (10, -30), (16, -13)]:
        cuts.append(cyl_y(P["guard_bolt_d"] / 2, -P["arm_y1"] - 1, P["arm_y1"] + 1, x, Hm + dz))
    for xf in (x0, x1):
        for k in range(4):
            a = math.radians(45 + 90 * k)
            y = P["ring_screw_r"] * math.cos(a); z = zc + P["ring_screw_r"] * math.sin(a)
            xs = xf if xf == x0 else xf - P["ring_screw_depth"]
            cuts.append(cyl_x(P["ring_screw_pilot_d"] / 2, xs, xs + P["ring_screw_depth"], y, z))
    for c in cuts:
        g = g.cut(c)
    return g.removeSplitter()

def grille(front=True):
    zc = z_ax; t = P["grille_t"]
    x0 = P["ring_x1"] if front else P["ring_x0"] - t
    x1 = x0 + t
    ro = P["ring_od"] / 2
    rim = cyl_x(ro, x0, x1, 0, zc).cut(cyl_x(P["rim_in"], x0 - 1, x1 + 1, 0, zc))
    r_in = P["hub_r"] if front else 14.0
    shapes = [rim]
    if front:
        shapes.append(cyl_x(r_in, x0, x1, 0, zc))
    else:
        shapes.append(cyl_x(r_in + 3.0, x0, x1, 0, zc).cut(cyl_x(r_in, x0 - 1, x1 + 1, 0, zc)))
    for rr in P["grille_rings"]:
        shapes.append(cyl_x(rr + P["ring_w"] / 2, x0, x1, 0, zc).cut(cyl_x(rr - P["ring_w"] / 2, x0 - 1, x1 + 1, 0, zc)))
    rs = r_in if front else r_in + 3.0
    for k in range(P["spokes"]):
        a = 360.0 * k / P["spokes"]
        sp = box(x0, x1, 0, P["rim_in"] + 1 - rs + 0.0, -P["spoke_w"] / 2, P["spoke_w"] / 2)
        # spoke along +Y from radius rs: build as box then rotate about X axis
        sp = Part.makeBox(x1 - x0, P["rim_in"] + 1 - rs + 1.0, P["spoke_w"], V(x0, rs - 1.0, -P["spoke_w"] / 2))
        sp.rotate(V(0, 0, 0), V(1, 0, 0), a)
        sp.translate(V(0, 0, zc))
        shapes.append(sp)
    g = fuse(shapes)
    if not front:   # notches where the guard arms pass through the rear-grille plane
        for sgn in (-1, 1):
            ya, yb = (P["arm_y0"], P["arm_y1"]) if sgn > 0 else (-P["arm_y1"], -P["arm_y0"])
            g = g.cut(box(x0 - 1, x1 + 1, ya - 0.5, yb + 0.5, zc - 60, Hm + P["arm_z_hi"] + 0.5))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        g = g.cut(cyl_x(P["grille_hole_d"] / 2, x0 - 1, x1 + 1, P["ring_screw_r"] * math.cos(a), zc + P["ring_screw_r"] * math.sin(a)))
    return g.removeSplitter()

def tray():
    z0 = P["base_t"]; w = P["tray_wall"]; fl = P["tray_floor"]
    xh, y0, y1 = P["tray_x"] / 2, P["tray_y0"], P["tray_y0"] + P["tray_y"]
    outer = box(-xh, xh, y0, y1, z0, z0 + P["tray_h"])
    inner = box(-xh + w, xh - w, y0 + w, y1 - w, z0 + fl, z0 + P["tray_h"] + 1)
    t = outer.cut(inner)
    # cable slot in the -x wall near the mast
    t = t.cut(box(-xh - 1, -xh + w + 1, y0 + 15, y0 + 35, z0 + fl + 4, z0 + fl + 16))
    for sx in (-29, 29):
        for yy in (y0 + 4, y1 - 4):
            t = t.cut(cyl_z(1.7, z0 - 1, z0 + fl + 1, sx, yy))
    return t.removeSplitter()

PARTS = {"base_mast": base_mast, "motor_plate": motor_plate, "guard_frame": guard_frame,
         "grille_front": lambda: grille(True), "grille_rear": lambda: grille(False), "tray": tray}
# print orientation: rotation applied to the assembly-frame solid, then dropped on z=0
PRINT_ROT = {"base_mast": None, "tray": None,
             "motor_plate": (V(0, 1, 0), -90),     # +x face up
             "grille_front": (V(0, 1, 0), -90), "grille_rear": (V(0, 1, 0), 90),
             "guard_frame": (V(1, 0, 0), 90)}      # +y side up, ring axis horizontal (supports)

def phantoms():
    lc = box(bar_x0, bar_x1, -P["lc_w"] / 2, P["lc_w"] / 2, bar_top - P["lc_len"], bar_top)
    motor = cyl_x(P["motor_d"] / 2, plate_x1, plate_x1 + P["motor_body_h"], 0, z_ax)
    prop = cyl_x(P["prop_d"] / 2, P["prop_x_min"], P["prop_x_max"], 0, z_ax)
    return {"loadcell": lc, "motor": motor, "prop": prop}

def write_stl(shape, path, rot):
    s = shape.copy()
    if rot is not None:
        s.rotate(V(0, 0, 0), rot[0], rot[1])
    bb = s.BoundBox
    s.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, -bb.ZMin))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.3)
    m.write(path)
    return m, s.BoundBox

def make_sheet(doc):
    ss = doc.addObject("Spreadsheet::Sheet", "Params")
    ss.set("A1", "param"); ss.set("B1", "value (mm unless noted)")
    for i, (k, v) in enumerate(sorted(P.items()), start=2):
        ss.set("A%d" % i, k); ss.set("B%d" % i, repr(v))
    return ss

if __name__ == "__main__":
    lines = []
    shapes = {}
    for name, fn in PARTS.items():
        s = fn()
        shapes[name] = s
        doc = App.newDocument(name)
        make_sheet(doc)
        o = doc.addObject("Part::Feature", name); o.Shape = s
        doc.recompute()
        doc.saveAs(os.path.join(OUT, name + ".FCStd"))
        Part.export([o], os.path.join(OUT, name + ".step"))
        m, bb = write_stl(s, os.path.join(OUT, name + ".stl"), PRINT_ROT[name])
        lines.append("%s: valid=%s solids=%d shells=%d volume=%.1f mm3 (%.1f cm3) bbox_assembly=(%.1f,%.1f,%.1f) print_bbox=(%.1f,%.1f,%.1f) mesh_isSolid=%s nonmanifold=%s tris=%d" % (
            name, s.isValid(), len(s.Solids), len(s.Shells), s.Volume, s.Volume / 1000.0,
            s.BoundBox.XLength, s.BoundBox.YLength, s.BoundBox.ZLength, bb.XLength, bb.YLength, bb.ZLength,
            m.isSolid(), m.hasNonManifolds(), m.CountFacets))
        App.closeDocument(name)
    # assembly with phantoms
    ph = phantoms()
    adoc = App.newDocument("assembly")
    for n, s in list(shapes.items()) + [("PHANTOM_" + k, v) for k, v in ph.items()]:
        o = adoc.addObject("Part::Feature", n); o.Shape = s
    adoc.recompute(); adoc.saveAs(os.path.join(OUT, "stand_assembly.FCStd"))
    Part.export([adoc.getObject(n) for n in shapes], os.path.join(OUT, "stand_assembly_printed_parts.step"))
    lines.append("")
    lines.append("axis height above table z_ax=%.1f mm = %.2f D; disc lowest tip %.1f mm = %.2f D (D=%.1f)" % (
        z_ax, z_ax / P["prop_d"], z_ax - P["prop_d"] / 2, (z_ax - P["prop_d"] / 2) / P["prop_d"], P["prop_d"]))
    lines.append("interference / clearance (mm, 0 volume = no overlap):")
    allp = dict(shapes); allp.update({"PH_" + k: v for k, v in ph.items()})
    names = list(allp)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = allp[names[i]], allp[names[j]]
            vol = a.common(b).Volume
            d = a.distToShape(b)[0]
            if {names[i], names[j]} == {"PH_motor", "PH_prop"}:
                continue
            if vol > 1e-3:
                lines.append("  %-14s vs %-14s common=%.3f mm3 min_dist=%.2f mm" % (names[i], names[j], vol, d))
    rim_area = math.pi * ((P["ring_od"] / 2) ** 2 - P["rim_in"] ** 2)
    for g in ("grille_front", "grille_rear"):
        solid = shapes[g].Volume / P["grille_t"] - rim_area
        lines.append("%s: solid fraction inside bore r<%.0f = %.2f (open %.2f)" % (g, P["rim_in"], solid / (math.pi * P["rim_in"] ** 2), 1 - solid / (math.pi * P["rim_in"] ** 2)))
    lines.append("key clearances (mm):")
    for a_, b_ in [("PH_prop", "guard_frame"), ("PH_prop", "grille_front"), ("PH_prop", "grille_rear"), ("motor_plate", "guard_frame"),
                   ("PH_loadcell", "guard_frame"), ("motor_plate", "grille_rear"), ("PH_motor", "grille_rear"), ("motor_plate", "base_mast"),
                   ("PH_prop", "motor_plate")]:
        lines.append("  %-12s vs %-14s %.2f" % (a_, b_, allp[a_].distToShape(allp[b_])[0]))
    lines.append("bar top z=%.1f, motor axis z=%.1f, fixed-end hole z=%s, free-end hole z=%s" % (bar_top, z_ax, fixed_holes_z, free_holes_z))
    open(os.path.join(OUT, "cad_checks.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
