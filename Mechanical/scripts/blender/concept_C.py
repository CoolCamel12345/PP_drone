"""CONCEPT C - AEROSPACE MINIMALIST. Single skeletal 4 mm plate (spine + blade arms), transverse
dorsal battery in the prop-free corridor, underslung FC pod, nose/tail fairings, two skid rails on blade struts.
PRELIMINARY; hardware dims are candidate/placeholder values."""
import math
import bpy
import ppd_lib as L
from ppd_lib import *

MX, MY = 58.0, 43.0         # stretched-X motor positions -> 144.6 mm diagonal
Z0, Z1 = -2.0, 2.0          # plate
BASE_Z = Z1
SPINE = [(66, 0), (42, 6), (-30, 9), (-66, 6), (-66, -6), (-30, -9), (42, -6)]

def arm_local(c, L_arm, w0=11.0, w1=8.0):
    pts = [(0, -w0 / 2), (L_arm, -w1 / 2), (L_arm, w1 / 2), (0, w0 / 2)]
    a = prism(c, "arm", pts, Z0, Z1)
    pad = cyl(c, "pad", 9.5, Z0, Z1, L_arm, 0, 40)
    a = union(c, a, pad)
    cuts = []
    for s in (14.0, 25.0, 36.0):
        cuts.append(prism(c, "w", [(s, -1.5), (s + 7.0, -1.5), (s + 9.0, 1.5), (s + 2.0, 1.5)], Z0 - 1, Z1 + 1))
    cut(c, a, cuts, join=True)
    return a

def build(c):
    motors = []
    # ---------------- skeletal plate
    plate = prism(c, "plate", SPINE, Z0, Z1)
    for sx in (1, -1):
        for sy in (1, -1):
            p0 = (sx * 8.0, sy * 5.0)
            p1 = (sx * MX, sy * MY)
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            Larm = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx))
            a = arm_local(c, Larm)
            rotate_about(a, ang)
            move(a, p0[0], p0[1], 0)
            plate = union(c, plate, a)
    cuts = []
    for sx in (1, -1):
        for sy in (1, -1):
            mx, my = sx * MX, sy * MY
            for dx in (-4.5, 4.5):
                for dy in (-4.5, 4.5):
                    cuts.append(hole_cyl(c, mx + dx, my + dy, 2.2, Z0 - 1, Z1 + 1, 16))
            cuts.append(hole_cyl(c, mx, my, 9.0, Z0 - 1, Z1 + 1))
            cuts.append(hole_cyl(c, sx * 28.0, sy * 21.0, 2.2, Z0 - 1, Z1 + 1, 16))     # strut screws
    for (x, y) in [(17.5, 5), (17.5, -5), (-17.5, 5), (-17.5, -5)]:
        cuts.append(hole_cyl(c, x, y, 3.2, Z0 - 1, Z1 + 1, 16))                          # FC pod M3
    for (x, y) in [(0, 6.2), (0, -6.2)]:
        pass
    cuts.append(prism(c, "w", [(-44, 3.6), (-34, 3.6), (-39, -3.6)], Z0 - 1, Z1 + 1))
    cuts.append(prism(c, "w", [(-32, -3.6), (-22, -3.6), (-27, 3.6)], Z0 - 1, Z1 + 1))
    cut(c, plate, cuts, join=True)
    finish(c, plate, "graphite", bev=0.5)
    add_part(c, plate, "frame_plate", (0, 0, 0))

    # ---------------- nose fairing with sloped top + window
    nose_poly = [(65.0, 0), (42, 5.4), (18, 6.9), (18, -6.9), (42, -5.4)]
    nose = prism(c, "nose", nose_poly, Z1, Z1 + 8.0)
    sl = prism_xz(c, "sl", [(18, Z1 + 8.0), (62, Z1 + 0.8), (66, Z1 + 0.8), (66, 20), (18, 20)], -12, 12)
    cut(c, nose, [sl])
    pocket = prism_xz(c, "pk", [(30, Z1 + 8.0 - 0.8 - 0.0 - (30 - 18) * 7.2 / 44 - 1.2), (42, Z1 + 8.0 - (42 - 18) * 7.2 / 44 - 1.2), (42, 20), (30, 20)], -3.6, 3.6)
    cut(c, nose, [pocket])
    finish(c, nose, "black", bev=0.5)
    add_part(c, nose, "nose_fairing", (0, 0, 36))
    zf = lambda x: Z1 + 8.0 - (x - 18) * 7.2 / 44
    win = prism_xz(c, "win", [(30.4, zf(30.4) - 1.15), (41.6, zf(41.6) - 1.15), (41.6, zf(41.6) - 0.05), (30.4, zf(30.4) - 0.05)], -3.4, 3.4, "glass")
    finish(c, win, "glass", bev=0.15, seg=1)
    add_part(c, win, "sensor_window", (14, 0, 46), kind="marking")
    stripe = prism_xz(c, "stripe", [(23, zf(23) - 0.1), (24.4, zf(24.4) - 0.1), (24.4, zf(24.4) + 0.3), (23, zf(23) + 0.3)], -6.4, 6.4, "accent")
    add_part(c, stripe, "accent_seam", (0, 0, 36), kind="marking")

    # ---------------- tail fairing
    tail = prism_xz(c, "tail", [(-65.4, Z1), (-46, Z1), (-46, Z1 + 5.2), (-65.4, Z1 + 2.6)], -5.2, 5.2)
    finish(c, tail, "black", bev=0.5)
    add_part(c, tail, "tail_fairing", (-28, 0, 30))
    label_text(c, "PP DRONE  C", -33.0, 0.0, Z1, size=2.6, depth=0.25)

    # ---------------- transverse dorsal battery cradle + strap + battery (placeholder)
    sad = box(c, "sad", -15.5, 15.5, -37, 37, Z1, Z1 + 1.4)
    ch1 = box(c, "ch1", -15.5, 15.5, 33.2, 37, Z1, Z1 + 17)
    ch2 = box(c, "ch2", -15.5, 15.5, -37, -33.2, Z1, Z1 + 17)
    cr = union(c, union(c, sad, ch1), ch2)
    cut(c, cr, [hole_cyl(c, 0, 4.0, 3.2, Z1 - 1, Z1 + 3), hole_cyl(c, 0, -4.0, 3.2, Z1 - 1, Z1 + 3),
                box(c, "lw", -8, 8, 33.0 - 3, 37 + 1, Z1 + 6, Z1 + 12), box(c, "lw", -8, 8, -37 - 1, -33.0 + 3, Z1 + 6, Z1 + 12)])
    finish(c, cr, "graphite", bev=0.5)
    add_part(c, cr, "battery_cradle", (0, 0, 70))
    battery_obj(c, "battery_PLACEHOLDER_64x28x20_transverse", -14, 14, -32, 32, Z1 + 1.4, Z1 + 21.4, (0, 0, 96))
    strap = box(c, "strap", -16.4, 16.4, 8.0, 15.0, Z1, Z1 + 22.8, "rubber")
    cut(c, strap, [box(c, "si", -14.6, 14.6, 7.0, 16.0, Z1 + 0.3, Z1 + 21.8)])
    finish(c, strap, "rubber", bev=0.3)
    add_part(c, strap, "battery_strap", (0, 0, 120), kind="hardware")
    for y in (4.0, -4.0):
        add_screw(c, f"cradle_screw_{y}", 3, 6, 0, y, Z1 + 1.4, up=True, explode=(0, 0, 90))

    # ---------------- FC pod (underslung) + cover + FC stack placeholder
    PO = [(-16, -20), (16, -20), (20, -16), (20, 16), (16, 20), (-16, 20), (-20, 16), (-20, -16)]
    pod = prism(c, "pod", PO, -13.4, Z0)
    pc = [box(c, "cav", -18.2, 18.2, -18.2, 18.2, -13.5, -3.8)]
    cut(c, pod, pc)
    vents = [box(c, "v", -12 + i * 6, -9.5 + i * 6, 17.0, 21.0, -11.0, -5.0) for i in range(5)] + \
            [box(c, "v", -12 + i * 6, -9.5 + i * 6, -21.0, -17.0, -11.0, -5.0) for i in range(5)]
    cut(c, pod, vents, join=True)
    cut(c, pod, [hole_cyl(c, x, y, 2.6, -4.5, Z0 + 0.5, 16) for (x, y) in [(17.5, 5), (17.5, -5), (-17.5, 5), (-17.5, -5)]], join=True)
    finish(c, pod, "graphite", bev=0.5)
    add_part(c, pod, "fc_pod", (0, 0, -24))
    cov = prism(c, "cov", PO, -14.6, -13.4)
    cut(c, cov, [hole_cyl(c, x, y, 3.2, -16, -12.5, 16) for (x, y) in [(15.5, 15.5), (15.5, -15.5), (-15.5, 15.5), (-15.5, -15.5)]], join=True)
    finish(c, cov, "black", bev=0.35)
    add_part(c, cov, "fc_pod_cover", (0, 0, -42))
    fc_stack(c, "FC_ESC_stack_PLACEHOLDER", 0, 0, -12.2, (0, 0, -32), standoff=3.2)
    for (x, y) in [(15.5, 15.5), (15.5, -15.5), (-15.5, 15.5), (-15.5, -15.5)]:
        add_screw(c, f"cover_screw_{x}_{y}", 3, 6, x, y, -14.6, up=False, explode=(0, 0, -54))
    for (x, y) in [(17.5, 5), (17.5, -5), (-17.5, 5), (-17.5, -5)]:
        add_screw(c, f"pod_screw_{x}_{y}", 3, 8, x, y, Z1, up=True, explode=(0, 0, 40))

    # ---------------- skids: rails + blade struts
    for sy in (1, -1):
        rail = cyl(c, "rail", 2.0, -46, 46, 0, 0, 20)
        rail.data.transform(Matrix.Rotation(math.radians(90), 4, 'Y'))
        rail.data.transform(Matrix.Translation((0, sy * 21.0, -23.0)))
        finish(c, rail, "gunmetal", bev=0.6, seg=3)
        add_part(c, rail, f"skid_rail_{'L' if sy > 0 else 'R'}", (0, sy * 30, -60))
        for sx in (1, -1):
            st = prism_xz(c, "strut", [(sx * 25.0, Z0), (sx * 31.0, Z0), (sx * 34.0, -23.0), (sx * 28.0, -23.0)], sy * 21.0 - 1.4, sy * 21.0 + 1.4, "graphite")
            finish(c, st, "graphite", bev=0.3)
            add_part(c, st, f"skid_strut_{'L' if sy > 0 else 'R'}{'F' if sx > 0 else 'A'}", (sx * 10, sy * 12, -44))
            add_screw(c, f"strut_screw_{sx}_{sy}", 2, 6, sx * 28.0, sy * 21.0, Z1, up=True, explode=(0, 0, 40))

    # ---------------- motors / props
    spin = dict(FL=True, FR=False, RR=True, RL=False)
    for tag, (sx, sy) in dict(FL=(1, 1), FR=(1, -1), RR=(-1, -1), RL=(-1, 1)).items():
        mx, my = sx * MX, sy * MY
        place_motor_prop(c, tag, mx, my, BASE_Z, spin[tag], (sx * 6, sy * 6, 40), (sx * 6, sy * 6, 66))
        motors.append((mx, my, BASE_Z + 17.5))
        for dx in (-4.5, 4.5):
            for dy in (-4.5, 4.5):
                add_screw(c, f"motor_screw_{tag}_{dx}_{dy}", 2, 5, mx + dx, my + dy, Z0, up=False, explode=(0, 0, -12))

    return dict(title="CONCEPT C - AEROSPACE MINIMALIST", motors=motors,
                detail=dict(loc=(120, 62, 42), target=(40, 0, 5), lens=70, fstop=8),
                assumptions=["Transverse battery assumes the central corridor between prop discs is >= battery width (28 mm) - verified by clearance check",
                             "Cantilevered battery cradle and 4 mm skeletal plate stiffness are UNVERIFIED (no analysis)",
                             "Hardware dims are candidate/placeholder; mass is a 100%-infill geometric upper bound"])
