"""CONCEPT A - COMPACT TACTICAL. Faceted two-half shell, integral swept arms, rear-loading battery pod,
four stilt feet. PRELIMINARY; hardware dims are candidate/placeholder values."""
import math
import ppd_lib as L
from ppd_lib import *

DIAG = 45.25            # motor (x,y) magnitude -> 128 mm diagonal
BASE_Z = -1.0           # motor base = arm top
ARM_T0, ARM_T1 = -6.0, -1.0
H = 13.0                # upper cover height
DECK = [(43, 0), (30, 17), (-20, 23), (-43, 14), (-43, -14), (-20, -23), (30, -17)]
POD_Z0, POD_Z1 = -30.0, -6.0

def top_z(x):           # sloped top surface of the cover
    return H - 9.0 * (x + 5.0) / 48.0 if x > -5 else H

def inset(pts, k):
    cx = sum(p[0] for p in pts) / len(pts)
    return [(cx + (x - cx) * k, y * k) for x, y in pts]

def arm_proto(c):
    trap = prism(c, "arm_t", [(8, -10), (8, 10), (58, 7), (58, -7)], ARM_T0, ARM_T1)
    pad = cyl(c, "pad", 11.0, ARM_T0, ARM_T1, 64, 0, 48)
    tail = prism(c, "tail", [(40, 7.2), (58, 7), (66, 10.5), (52, 11)], ARM_T0, ARM_T1)
    tail2 = prism(c, "tail2", [(40, -7.2), (58, -7), (66, -10.5), (52, -11)], ARM_T0, ARM_T1)
    a = union(c, trap, pad)
    a = union(c, a, tail)
    a = union(c, a, tail2)
    return a

def build(c):
    motors = []
    # ---------------- lower deck with integral swept arms (one print)
    deck = prism(c, "deck", DECK, -6.0, 0.0)
    for ang in (45, 135, 225, 315):
        a = arm_proto(c)
        rotate_about(a, ang)
        deck = union(c, deck, a)
    cuts = []
    for sx in (1, -1):
        for sy in (1, -1):
            mx, my = sx * DIAG, sy * DIAG
            for dx in (-4.5, 4.5):
                for dy in (-4.5, 4.5):
                    cuts.append(hole_cyl(c, mx + dx, my + dy, 2.2, -8, 1))
            cuts.append(hole_cyl(c, mx, my, 9.0, -8, 1))
            cuts.append(hole_cyl(c, sx * 36.0, sy * 36.0, 2.2, -8, 1))     # foot screw
    for (x, y) in [(-30, -9), (-30, 9), (22, -10), (22, 10)]:
        cuts.append(hole_cyl(c, x, y, 2.6, -8, 1))                          # pod attach
    for ang in (45, 135, 225, 315):
        s = box(c, "slot", 26, 44, -1.2, 1.2, -7, -0.5)
        rotate_about(s, ang)
        cuts.append(s)
    cut(c, deck, cuts, join=True)
    finish(c, deck, "graphite", bev=0.7)
    add_part(c, deck, "deck_lower_with_arms", (0, 0, 0))

    # ---------------- upper cover (hollow, sloped nose, vents, window pocket)
    cover = prism(c, "cover", inset(DECK, 0.92), 0.0, H)
    slope = prism_xz(c, "slope", [(-5, H), (46, top_z(46)), (60, top_z(46)), (60, 30), (-5, 30)], -40, 40)
    cutl = [slope, box(c, "cav", -31, 12, -18, 18, -0.1, 9.6)]
    for i in range(4):
        v = box(c, "vent", -1.3, 1.3, -9, 9, 6, H + 2)
        move(v, -39 + i * 2.9)
        cutl.append(v)
    cutl.append(prism_xz(c, "pocket", [(22, top_z(22) - 1.4), (36, top_z(36) - 1.4), (36, 30), (22, 30)], -7, 7))
    cut(c, cover, cutl)
    finish(c, cover, "graphite", bev=0.6)
    add_part(c, cover, "cover_upper", (0, 0, 46))

    wz = lambda x: top_z(x) - 1.4
    win = prism_xz(c, "win", [(22.4, wz(22.4) + 0.05), (35.6, wz(35.6) + 0.05), (35.6, wz(35.6) + 1.15), (22.4, wz(22.4) + 1.15)], -6.6, 6.6, "glass")
    finish(c, win, "glass", bev=0.2, seg=1)
    add_part(c, win, "sensor_window", (24, 0, 60), kind="marking")

    # ---------------- FC stack placeholder + deck screws
    fc_stack(c, "FC_ESC_stack_PLACEHOLDER", -9, 0, 0.8, (0, 0, 24), standoff=3.2)
    for (x, y) in [(-26, -14), (-26, 14), (6, -15), (6, 15)]:
        add_screw(c, f"deck_screw_{x}_{y}", 3, 6, x, y, 0.0, up=True, explode=(0, 0, 60))

    # ---------------- battery pod (drawer, rear loading) + door
    pod_poly = [(34, -12), (34, 12), (28, 18), (-36, 18), (-36, -18), (28, -18)]
    pod = prism(c, "pod", pod_poly, POD_Z0, POD_Z1)
    pcuts = [box(c, "bay", -40, 33.2, -15, 15, POD_Z0 + 2.0, POD_Z1 - 1.6)]
    for i in range(5):
        pcuts.append(box(c, "pv", -20 + i * 10, -17 + i * 10, -22, 22, POD_Z0 - 1, POD_Z0 + 1.2))
    for (x, y) in [(-30, -9), (-30, 9), (22, -10), (22, 10)]:
        pcuts.append(hole_cyl(c, x, y, 3.2, POD_Z0 - 1, POD_Z0 + 2.2))
    cut(c, pod, pcuts)
    finish(c, pod, "graphite", bev=0.7)
    add_part(c, pod, "battery_pod", (0, 0, -40))
    door = box(c, "door", -38.4, -36.0, -17.5, 17.5, POD_Z0 + 0.5, POD_Z1 - 0.5)
    finish(c, door, "black", bev=0.5)
    add_part(c, door, "pod_door", (-45, 0, -40))
    latch = box(c, "latch", -39.0, -38.4, -6, 6, POD_Z0 + 9, POD_Z0 + 13, "accent")
    add_part(c, finish(c, latch, "accent", bev=0.2, seg=1), "pod_latch_accent", (-50, 0, -40), kind="marking")
    battery_obj(c, "battery_PLACEHOLDER_64x28x20", -33, 31, -14, 14, POD_Z0 + 2.2, POD_Z0 + 22.2, (-70, 0, -40))
    for (x, y) in [(-30, -9), (-30, 9), (22, -10), (22, 10)]:
        add_screw(c, f"pod_screw_{x}_{y}", 3, 8, x, y, POD_Z0, up=False, explode=(0, 0, -70))

    # ---------------- stilt feet (printed, bolted under the arms) + rubber pads
    foot = prism_xz(c, "foot", [(-4.5, 0), (4.5, 0), (3.2, -26.5), (-3.2, -26.5)], -4.0, 4.0)
    finish(c, foot, "graphite", bev=0.5)
    pad_rub = box(c, "pad", -3.4, 3.4, -4.4, 4.4, -29.0, -26.5, "rubber")
    finish(c, pad_rub, "rubber", bev=0.4)
    for tag, (sx, sy) in dict(FL=(1, 1), FR=(1, -1), RR=(-1, -1), RL=(-1, 1)).items():
        ang = math.degrees(math.atan2(sy, sx))
        fx, fy = sx * 36.0, sy * 36.0
        instance(c, foot, f"foot_{tag}", (fx, fy, ARM_T0), rotz=ang, explode=(sx * 18, sy * 18, -22), kind="printed")
        instance(c, pad_rub, f"foot_pad_{tag}", (fx, fy, ARM_T0), rotz=ang, explode=(sx * 18, sy * 18, -36), kind="hardware")

    # ---------------- motors, props, motor screws
    spin = dict(FL=True, FR=False, RR=True, RL=False)
    for tag, (sx, sy) in dict(FL=(1, 1), FR=(1, -1), RR=(-1, -1), RL=(-1, 1)).items():
        mx, my = sx * DIAG, sy * DIAG
        place_motor_prop(c, tag, mx, my, BASE_Z, spin[tag], (sx * 6, sy * 6, 40), (sx * 6, sy * 6, 62))
        motors.append((mx, my, BASE_Z + 17.5))
        for dx in (-4.5, 4.5):
            for dy in (-4.5, 4.5):
                add_screw(c, f"motor_screw_{tag}_{dx}_{dy}", 2, 5, mx + dx, my + dy, ARM_T0, up=False, explode=(0, 0, -14))

    # ---------------- markings
    label_text(c, "PP DRONE  A", -17.0, 0.0, H, size=3.0, depth=0.3)
    sb = box(c, "stripe", 8.0, 10.0, -13.5, 13.5, top_z(8) - 0.15, top_z(8) + 0.25, "accent")
    add_part(c, sb, "accent_stripe", (0, 0, 50), kind="marking")

    return dict(title="CONCEPT A - COMPACT TACTICAL", motors=motors,
                detail=dict(loc=(DIAG * 0.9 + 80, DIAG * 0.9 + 55, 26), target=(DIAG * 0.9, DIAG * 0.9, 2), lens=70, fstop=8),
                assumptions=["Hardware envelopes are candidate/placeholder values (BOM.md)",
                             "Prop blade plane estimated 17.5 mm above motor base; real hub/shaft retention unverified",
                             "Mass shown is a 100%-infill geometric upper bound; no slicer or structural analysis run"])
