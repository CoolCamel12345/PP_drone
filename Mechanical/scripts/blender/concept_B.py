"""CONCEPT B - MODULAR INDUSTRIAL. Two-plate chassis clamping four replaceable arms, bolt-on motor
cassettes, top service hatch over the FC stack, underslung strapped battery tray, bolt-on skids.
PRELIMINARY; hardware dims are candidate/placeholder values."""
import math
import bpy
import ppd_lib as L
from ppd_lib import *

D = 46.67                   # motor (x,y) -> 132 mm diagonal
ZB0, ZB1 = -2.0, 1.0        # bottom plate
ZT0, ZT1 = 7.0, 10.0        # top plate (arms sandwiched z 1..7)
ARM_Z0, ARM_Z1 = 1.0, 7.0
CASS_T = 3.0
BASE_Z = ARM_Z1 + CASS_T    # motor base
PLATE = [(-26, -24), (26, -24), (34, -16), (34, 16), (26, 24), (-26, 24), (-34, 16), (-34, -16)]
ARM_R = D * math.sqrt(2)

def plate_cuts(c, z0, z1, top):
    cuts = []
    for ang in (45, 135, 225, 315):
        for r in (27.0, 33.0):
            a = math.radians(ang)
            cuts.append(hole_cyl(c, r * math.cos(a), r * math.sin(a), 3.4, z0 - 1, z1 + 1, 20))
    for (x, y) in [(27, 12), (27, -12), (-27, 12), (-27, -12), (0, 19), (0, -19)]:
        cuts.append(hole_cyl(c, x, y, 3.4, z0 - 1, z1 + 1, 20))
    if top:
        for sx in (-13, 13):
            for sy in (-13, 13):
                cuts.append(hole_cyl(c, sx, sy, 2.2, z0 - 1, z1 + 1, 16))
        for (x, y) in [(15.5, 15.5), (15.5, -15.5), (-15.5, 15.5), (-15.5, -15.5)]:
            cuts.append(hole_cyl(c, x, y, 2.6, z0 - 1, z1 + 1, 16))
        cuts.append(box(c, "w", -9, 9, -9, 9, z0 - 1, z1 + 1))         # cable window under FC stack
    else:
        for x in (-11, 11):
            cuts.append(box(c, "strap", x - 2.2, x + 2.2, -17, 17, z0 - 1, z1 + 1))    # battery strap slots
        cuts.append(box(c, "lw", -7, 7, -9, 9, z0 - 1, z1 + 1))
        for (x, y) in [(28, 21), (28, -21), (-28, 21), (-28, -21)]:
            cuts.append(hole_cyl(c, x, y, 3.4, z0 - 1, z1 + 1, 20))                 # skid strut screws
        for (x, y) in [(-30, 0), (30, 0), (0, 12.5), (0, -12.5)]:
            pass
    return cuts

def build(c):
    motors = []
    # ---------------- chassis plates
    pb = prism(c, "pb", PLATE, ZB0, ZB1)
    cut(c, pb, plate_cuts(c, ZB0, ZB1, False), join=True)
    finish(c, pb, "graphite", bev=0.5)
    add_part(c, pb, "plate_bottom", (0, 0, -34))
    pt = prism(c, "pt", PLATE, ZT0, ZT1)
    cut(c, pt, plate_cuts(c, ZT0, ZT1, True), join=True)
    finish(c, pt, "graphite", bev=0.5)
    add_part(c, pt, "plate_top", (0, 0, 40))

    # ---------------- standoffs (hex, M3)
    so_bm = prism_bm(circle_pts(3.2, 6), 0, ZT0 - ZB1)
    so_me = bpy.data.meshes.new("standoff"); so_bm.to_mesh(so_me); so_bm.free()
    so_me.materials.append(c.mats["gunmetal"])
    for i, (x, y) in enumerate([(27, 12), (27, -12), (-27, 12), (-27, -12), (0, 19), (0, -19)]):
        ob = bpy.data.objects.new(f"B_standoff_{i}", so_me); L.link(c, ob)
        ob.location = (x, y, ZB1)
        c.parts.append(dict(obj=ob, explode=(0, 0, -12), kind="hardware"))

    # ---------------- arms (replaceable) + clamp holes + lightening windows
    arm_pts = [(16, -6.0), (16, 6.0), (ARM_R + 6, 5.0), (ARM_R + 10, 0.0), (ARM_R + 6, -5.0)]
    spin = dict(FL=True, FR=False, RR=True, RL=False)
    for tag, (sx, sy) in dict(FL=(1, 1), FR=(1, -1), RR=(-1, -1), RL=(-1, 1)).items():
        ang = math.degrees(math.atan2(sy, sx))
        arm = prism(c, "arm", arm_pts, ARM_Z0, ARM_Z1)
        cs = []
        for r in (27.0, 33.0):
            cs.append(hole_cyl(c, r, 0, 3.4, ARM_Z0 - 1, ARM_Z1 + 1, 20))
        for r in (ARM_R - 5, ARM_R + 5):
            cs.append(hole_cyl(c, r, 0, 3.4, ARM_Z0 - 1, ARM_Z1 + 1, 20))      # cassette M3
        for r0 in (40.0, 49.0):
            cs.append(prism(c, "win", [(r0, -2.2), (r0 + 6.5, -2.2), (r0 + 3.25, 2.4)] if r0 == 40.0 else [(r0, 2.2), (r0 + 6.5, 2.2), (r0 + 3.25, -2.4)], ARM_Z0 - 1, ARM_Z1 + 1))
        cut(c, arm, cs, join=True)
        finish(c, arm, "graphite", bev=0.45)
        rotate_about(arm, ang)
        add_part(c, arm, f"arm_{tag}", (sx * 26, sy * 26, 12))
        # motor cassette
        cass = prism(c, "cass", [(ARM_R - 10, -9), (ARM_R + 9, -9), (ARM_R + 11, -7), (ARM_R + 11, 7), (ARM_R + 9, 9), (ARM_R - 10, 9)], ARM_Z1, ARM_Z1 + CASS_T)
        cc = [hole_cyl(c, ARM_R, 0, 9.0, ARM_Z1 - 1, BASE_Z + 1)]
        for dx in (-4.5, 4.5):
            for dy in (-4.5, 4.5):
                cc.append(hole_cyl(c, ARM_R + dx, dy, 2.2, ARM_Z1 - 1, BASE_Z + 1, 16))
        for r in (ARM_R - 5, ARM_R + 5):
            pass
        cut(c, cass, cc, join=True)
        finish(c, cass, "gunmetal", bev=0.4)
        rotate_about(cass, ang)
        add_part(c, cass, f"motor_cassette_{tag}", (sx * 30, sy * 30, 34))
        mx, my = sx * D, sy * D
        place_motor_prop(c, tag, mx, my, BASE_Z, spin[tag], (sx * 8, sy * 8, 52), (sx * 8, sy * 8, 84))
        motors.append((mx, my, BASE_Z + 17.5))
        # fasteners: arm clamp (top), cassette M3, motor M2 (from below cassette)
        for r in (27.0, 33.0):
            a = math.radians(ang)
            add_screw(c, f"clamp_screw_{tag}_{int(r)}", 3, 14, r * math.cos(a), r * math.sin(a), ZT1, up=True, explode=(0, 0, 66))
        for r in (ARM_R - 5, ARM_R + 5):
            a = math.radians(ang)
            add_screw(c, f"cassette_screw_{tag}_{int(r)}", 3, 8, r * math.cos(a), r * math.sin(a), BASE_Z - 0.0 + 0.0, up=True, explode=(sx * 8, sy * 8, 44))
        for dx in (-4.5, 4.5):
            for dy in (-4.5, 4.5):
                pass

    # ---------------- FC stack + service hatch (captive screws)
    fc_stack(c, "FC_ESC_stack_PLACEHOLDER", 0, 0, ZT1 + 0.4, (0, 0, 70), standoff=3.2)
    hx = 19.0
    hatch = prism(c, "hatch", [(-hx + 5, -hx), (hx - 5, -hx), (hx, -hx + 5), (hx, hx - 5), (hx - 5, hx), (-hx + 5, hx), (-hx, hx - 5), (-hx, -hx + 5)], ZT1, ZT1 + 12.5)
    cut(c, hatch, [prism(c, "cav", [(-12.5, -16.5), (12.5, -16.5), (16.5, -12.5), (16.5, 12.5), (12.5, 16.5), (-12.5, 16.5), (-16.5, 12.5), (-16.5, -12.5)], ZT1 - 0.1, ZT1 + 9.8)])
    vents = []
    for i in range(5):
        z = ZT1 + 2.6 + i * 1.9
        vents.append(box(c, "vent", -9, 9, 14.5, hx + 1, z, z + 1.0))
        vents.append(box(c, "vent", -9, 9, -hx - 1, -14.5, z, z + 1.0))
    cut(c, hatch, vents, join=True)
    cut(c, hatch, [hole_cyl(c, x, y, 2.6, ZT1 + 2.0, ZT1 + 14, 16) for (x, y) in [(15.5, 15.5), (15.5, -15.5), (-15.5, 15.5), (-15.5, -15.5)]], join=True)
    finish(c, hatch, "black", bev=0.4, seg=1)
    add_part(c, hatch, "service_hatch", (0, 0, 98))
    for (x, y) in [(15.5, 15.5), (15.5, -15.5), (-15.5, 15.5), (-15.5, -15.5)]:
        add_screw(c, f"hatch_screw_{x}_{y}", 3, 6, x, y, ZT1 + 12.5, up=True, explode=(0, 0, 120))
    label_text(c, "PP DRONE", 0, -3.0, ZT1 + 12.5, size=4.2, depth=0.3)
    label_text(c, "B", 0, 4.5, ZT1 + 12.5, size=6.0, depth=0.3, name="label_B")
    acc = box(c, "acc", -9, 9, 16.2, 17.6, ZT1 + 12.5 - 0.1, ZT1 + 12.8, "accent")
    add_part(c, acc, "accent_latch_bar", (0, 0, 98), kind="marking")

    # ---------------- battery tray + strap (underslung)
    tray = prism(c, "tray", [(-36, -17.5), (36, -17.5), (36, 17.5), (-36, 17.5)], -26.0, ZB0)
    tc = [box(c, "bay", -36.5, 33.5, -15.0, 15.0, -24.0, ZB0 + 0.1)]
    for x in (-24, -8, 8, 24):
        tc.append(box(c, "win", x - 5, x + 5, -18.5, 18.5, -21.5, -7.5))      # side windows
    for x in (-11, 11):
        tc.append(box(c, "strapslot", x - 2.4, x + 2.4, -16, 16, -27, -25))
    for (x, y) in [(24, 0), (-24, 0)]:
        pass
    cut(c, tray, tc)
    finish(c, tray, "graphite", bev=0.6)
    add_part(c, tray, "battery_tray", (0, 0, -48))
    endcap = box(c, "endcap", 33.6, 36.4, -15.0, 15.0, -24.0, ZB0 - 0.1)
    endcap2 = box(c, "endcap2", -36.4, -33.6, -15.0, 15.0, -24.0, ZB0 - 0.1)
    bpack = battery_obj(c, "battery_PLACEHOLDER_64x28x20", -33.5, 30.5, -14, 14, -23.9, -3.9, (-60, 0, -48))
    bpack.location.z += 0.0
    bpy.data.objects.remove(endcap, do_unlink=True); bpy.data.objects.remove(endcap2, do_unlink=True)
    strap = box(c, "strap", -14.5, -7.5, -20, 20, -28.0, ZB0 + 0.4, "rubber")
    sc_ = [box(c, "si", -15, -7, -17.5, 17.5, -26.2, ZB0 + 0.3)]
    cut(c, strap, sc_)
    finish(c, strap, "rubber", bev=0.3)
    add_part(c, strap, "battery_strap", (-30, 0, -60), kind="hardware")

    # ---------------- bolt-on skids
    for sy in (1, -1):
        tube = cyl(c, "skid", 3.0, -40, 40, 0, 0, 24)
        tube.data.transform(Matrix.Rotation(math.radians(90), 4, 'Y'))
        tube.data.transform(Matrix.Translation((0, sy * 30.0, -34.0)))
        # end caps rounded
        finish(c, tube, "gunmetal", bev=0.8, seg=3)
        add_part(c, tube, f"skid_{'L' if sy > 0 else 'R'}", (0, sy * 40, -70))
        for sx in (1, -1):
            st = prism_yz(c, "strut", [(sy * 19.0, ZB0), (sy * 25.0, ZB0), (sy * 33.0, -33.0), (sy * 27.0, -33.0)], sx * 28 - 4, sx * 28 + 4, "graphite")
            cut(c, st, [hole_cyl(c, sx * 24, sy * 22.0, 3.4, -4, 0.0, 16)]) if False else None
            finish(c, st, "graphite", bev=0.4)
            add_part(c, st, f"skid_strut_{'L' if sy > 0 else 'R'}{'F' if sx > 0 else 'A'}", (sx * 0, sy * 30, -52))
            add_screw(c, f"strut_screw_{sx}_{sy}", 3, 8, sx * 28, sy * 21.0, ZB1 + 0.0, up=True, explode=(0, 0, 20))

    return dict(title="CONCEPT B - MODULAR INDUSTRIAL", motors=motors,
                detail=dict(loc=(D * 0.8 + 75, D * 0.8 + 52, 34), target=(D * 0.8, D * 0.8, 10), lens=70, fstop=8),
                assumptions=["Arms, cassettes, plates are independent printed parts; hardware dims are candidate/placeholder",
                             "Arm clamp stack assumes 6 mm arm between two 3 mm plates; bolt lengths TBD with real print tolerances",
                             "Mass shown is a 100%-infill geometric upper bound; no slicer or structural analysis run"])
