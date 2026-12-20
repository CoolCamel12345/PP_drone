"""CONCEPT D - PROTECTIVE / ROBUST. Armoured two-level hull, roll arches, perimeter prop-guard hoops on
under-blade spokes (open props, guards clear the blade plane), deep arms, tall legs with skid rails.
PRELIMINARY; hardware dims are candidate/placeholder values."""
import math
import bpy
import ppd_lib as L
from ppd_lib import *

D = 49.5                    # motor (x,y) -> 140 mm diagonal
ARM_R = D * math.sqrt(2)    # 70.0
PL0, PL1 = -6.0, -2.0       # chassis plate
ARM0 = -10.0                # arm bottom (top at -2)
BASE_Z = -2.0
SH_TOP = 8.0
PLATE = [(35, -14), (35, 14), (24, 29), (-24, 29), (-35, 14), (-35, -14), (-24, -29), (24, -29)]
HULL = [(33, -12), (33, 12), (22, 20), (-22, 20), (-33, 12), (-33, -12), (-22, -20), (22, -20)]
SHELL = [(31, -9), (31, 9), (21, 20), (-21, 20), (-31, 9), (-31, -9), (-21, -20), (21, -20)]
LEG_Z = -44.0

def guard_template(c):
    ring = cyl(c, "ring", 45.0, 11.0, 19.0, 0, 0, 72)
    cut(c, ring, [cyl(c, "ri", 41.0, 10.0, 20.0, 0, 0, 72)])
    collar = cyl(c, "col", 12.6, 6.5, 12.0, 0, 0, 40)
    ring = union(c, ring, collar)
    for ang in (0, 90, 270):
        sp = box(c, "spk", 11.0, 43.5, -2.5, 2.5, 6.5, 12.0)
        rotate_about(sp, ang)
        ring = union(c, ring, sp)
    cut(c, ring, [cyl(c, "cb", 10.3, 5.0, 13.0, 0, 0, 40)])
    finish(c, ring, "black", bev=0.35)
    return ring

def build(c):
    motors = []
    # ---------------- chassis plate + deep arms (one print)
    plate = prism(c, "plate", PLATE, PL0, PL1)
    for ang in (45, 135, 225, 315):
        a = prism(c, "arm", [(16, -8), (16, 8), (ARM_R - 6, 6.5), (ARM_R + 2, 5.5), (ARM_R + 2, -5.5), (ARM_R - 6, -6.5)], ARM0, PL1)
        pad = cyl(c, "pad", 12.0, ARM0, PL1, ARM_R, 0, 48)
        a = union(c, a, pad)
        rotate_about(a, ang)
        plate = union(c, plate, a)
    cuts = []
    for sx in (1, -1):
        for sy in (1, -1):
            mx, my = sx * D, sy * D
            for dx in (-4.5, 4.5):
                for dy in (-4.5, 4.5):
                    cuts.append(hole_cyl(c, mx + dx, my + dy, 2.2, ARM0 - 1, PL1 + 1, 16))
            cuts.append(hole_cyl(c, mx, my, 9.0, ARM0 - 1, PL1 + 1))
            cuts.append(hole_cyl(c, sx * 32.5, sy * 32.5, 2.2, ARM0 - 1, PL1 + 1, 16))     # leg screws
    for (x, y) in [(28, 0), (-28, 0), (0, 25), (0, -25)]:
        cuts.append(hole_cyl(c, x, y, 3.2, PL0 - 1, PL1 + 1, 16))                        # hull/shell posts
    cut(c, plate, cuts, join=True)
    finish(c, plate, "graphite", bev=0.6)
    add_part(c, plate, "chassis_plate_with_arms", (0, 0, 0))

    # ---------------- lower hull (battery bay, rear loading) + door
    hull = prism(c, "hull", HULL, -28.0, PL0)
    cut(c, hull, [box(c, "bay", -40, 33.0, -15.8, 15.8, -26.0, PL0 - 1.6)])
    ribs = [box(c, "rib", -26 + i * 13.0, -24 + i * 13.0, -22, 22, -29, -26.4) for i in range(5)]
    cut(c, hull, ribs, join=True)
    cut(c, hull, [hole_cyl(c, x, y, 3.2, -29, -26) for (x, y) in [(28, 0), (-28, 0)]] + [hole_cyl(c, 0, y, 3.2, -29, -26) for y in (17.5, -17.5)], join=True)
    finish(c, hull, "graphite", bev=0.6)
    add_part(c, hull, "battery_hull", (0, 0, -34))
    door = box(c, "door", -35.6, -33.0, -19.5, 19.5, -27.5, PL0 - 0.5)
    finish(c, door, "black", bev=0.5)
    add_part(c, door, "hull_door", (-40, 0, -34))
    latch = box(c, "latch", -36.3, -35.6, -6, 6, -22, -17, "accent")
    add_part(c, finish(c, latch, "accent", bev=0.2, seg=1), "door_latch_accent", (-46, 0, -34), kind="marking")
    battery_obj(c, "battery_PLACEHOLDER_64x28x20", -33.0, 31.0, -14, 14, -25.8, -5.8, (-70, 0, -34))
    for (x, y) in [(28, 0), (-28, 0)]:
        add_screw(c, f"hull_screw_{x}", 3, 10, x, y, -28.0, up=False, explode=(0, 0, -50))
    for y in (17.5, -17.5):
        add_screw(c, f"hull_screw_y{y}", 3, 10, 0, y, -28.0, up=False, explode=(0, 0, -50))

    # ---------------- upper armoured shell (FC bay) with visor + side ribs
    sh = prism(c, "shell", SHELL, PL1, SH_TOP)
    cut(c, sh, [box(c, "cav", -28, 28, -17.2, 17.2, PL1 - 0.1, SH_TOP - 1.4)])
    cuts = []
    for i in range(4):
        cuts.append(box(c, "slot", -18 + i * 10, -15 + i * 10, 14.0, 21.0, 0.0, 5.5))
        cuts.append(box(c, "slot", -18 + i * 10, -15 + i * 10, -21.0, -14.0, 0.0, 5.5))
    cut(c, sh, cuts, join=True)
    cut(c, sh, [hole_cyl(c, x, y, 3.2, PL1 - 1, PL1 + 4, 16) for (x, y) in [(28, 0), (-28, 0)]] + [hole_cyl(c, 0, y, 3.2, SH_TOP - 3.0, SH_TOP + 1, 16) for y in (17.0, -17.0)], join=True)
    finish(c, sh, "graphite", bev=0.7)
    add_part(c, sh, "shell_upper", (0, 0, 54))
    visor = prism(c, "visor", [(33.5, 0), (31.0, 8.6), (27.0, 8.6), (27.0, -8.6), (31.0, -8.6)], PL1, SH_TOP - 1.0, "black")
    finish(c, visor, "black", bev=0.5)
    add_part(c, visor, "nose_visor", (14, 0, 66))
    lens = prism_xz(c, "lens", [(33.0, 1.2), (33.4, 1.2), (33.4, 4.6), (33.0, 4.6)], -3.0, 3.0, "glass")
    add_part(c, lens, "sensor_lens", (22, 0, 66), kind="marking")
    fc_stack(c, "FC_ESC_stack_PLACEHOLDER", 0, 0, PL1 - 0.2, (0, 0, 24), standoff=3.2)
    for (x, y) in [(28, 0), (-28, 0)]:
        add_screw(c, f"shell_screw_{x}", 3, 8, x, y, SH_TOP, up=True, explode=(0, 0, 80))
    for y in (17.0, -17.0):
        add_screw(c, f"shell_screw_y{y}", 3, 8, 0, y, SH_TOP, up=True, explode=(0, 0, 80))
    label_text(c, "PP DRONE  D", -12.0, 0.0, SH_TOP, size=3.2, depth=0.3)

    # ---------------- roll arches (printed, stand on plate ledge) + spine bar
    arch_prof = [(-25.5, PL1), (-25.5, 8.0), (-17.5, 19.0), (17.5, 19.0), (25.5, 8.0), (25.5, PL1),
                 (21.5, PL1), (21.5, 7.0), (15.5, 15.2), (-15.5, 15.2), (-21.5, 7.0), (-21.5, PL1)]
    for xc, nm in ((5.5, "front"), (-5.5, "rear")):
        ar = prism_yz(c, f"arch_{nm}", arch_prof, xc - 2.5, xc + 2.5, "graphite")
        cut(c, ar, [hole_cyl(c, xc, y, 3.2, PL1 - 1, PL1 + 5, 16) for y in ()]) if False else None
        finish(c, ar, "graphite", bev=0.6)
        add_part(c, ar, f"roll_arch_{nm}", (xc * 6, 0, 44))
    bar = box(c, "bar", -8.0, 8.0, -5.0, 5.0, 14.2, 19.0)
    finish(c, bar, "graphite", bev=0.5)
    add_part(c, bar, "roll_arch_spine", (0, 0, 60))
    for ex_y in (23.5, -23.5):
        for xc in (5.5, -5.5):
            pass

    # ---------------- prop guards (printed template instanced x4) + motors/props
    gt = guard_template(c)
    gt.name = "D_guard_template"
    c.col.objects.unlink(gt)
    spin = dict(FL=True, FR=False, RR=True, RL=False)
    for tag, (sx, sy) in dict(FL=(1, 1), FR=(1, -1), RR=(-1, -1), RL=(-1, 1)).items():
        mx, my = sx * D, sy * D
        ang = math.degrees(math.atan2(sy, sx))
        g = bpy.data.objects.new(f"D_prop_guard_{tag}", gt.data)
        L.link(c, g)
        g.location = (mx, my, BASE_Z)
        g.rotation_euler = (0, 0, math.radians(ang))
        c.parts.append(dict(obj=g, explode=(sx * 18, sy * 18, 86), kind="printed"))
        place_motor_prop(c, tag, mx, my, BASE_Z, spin[tag], (sx * 6, sy * 6, 40), (sx * 6, sy * 6, 66))
        motors.append((mx, my, BASE_Z + 17.5))
        for dx in (-4.5, 4.5):
            for dy in (-4.5, 4.5):
                add_screw(c, f"motor_screw_{tag}_{dx}_{dy}", 2, 5, mx + dx, my + dy, ARM0, up=False, explode=(0, 0, -16))
    bpy.data.objects.remove(gt, do_unlink=True) if gt.name in bpy.data.objects else None

    # ---------------- tall legs + skid rails
    leg = prism_xz(c, "leg", [(-4.5, ARM0), (4.5, ARM0), (7.5, LEG_Z + 3), (-1.5, LEG_Z + 3)], -4.0, 4.0, "graphite")
    finish(c, leg, "graphite", bev=0.5)
    pad_r = box(c, "pad", -6.0, 8.0, -5.2, 5.2, LEG_Z, LEG_Z + 3.2, "rubber")
    finish(c, pad_r, "rubber", bev=0.4)
    for tag, (sx, sy) in dict(FL=(1, 1), FR=(1, -1), RR=(-1, -1), RL=(-1, 1)).items():
        ang = math.degrees(math.atan2(sy, sx))
        fx, fy = sx * 32.5, sy * 32.5
        instance(c, leg, f"leg_{tag}", (fx, fy, 0), rotz=ang, explode=(sx * 12, sy * 12, -50), kind="printed")
        instance(c, pad_r, f"leg_pad_{tag}", (fx, fy, 0), rotz=ang, explode=(sx * 12, sy * 12, -72), kind="hardware")
        add_screw(c, f"leg_screw_{tag}", 2, 8, fx, fy, PL1, up=True, explode=(0, 0, 24))
    for sy in (1, -1):
        rail = cyl(c, "rail", 2.6, -52, 52, 0, 0, 20)
        rail.data.transform(Matrix.Rotation(math.radians(90), 4, 'Y'))
        rail.data.transform(Matrix.Translation((0, sy * 36.5, LEG_Z + 5.0)))
        finish(c, rail, "gunmetal", bev=0.8, seg=3)
        add_part(c, rail, f"skid_rail_{'L' if sy > 0 else 'R'}", (0, sy * 30, -62))

    return dict(title="CONCEPT D - PROTECTIVE / ROBUST", motors=motors,
                detail=dict(loc=(D + 10 + 62, D + 60, 42), target=(D + 10, D, 12), lens=70, fstop=8),
                assumptions=["Prop guards are partial-height hoops with 2.75 mm radial tip clearance; guard drag/thrust loss and vibration NOT evaluated",
                             "Guard clamp collar assumes a plain Ø19.9 mm motor bell; real motor can interface must be verified",
                             "Hardware dims are candidate/placeholder; mass is a 100%-infill geometric upper bound; no structural analysis"])
