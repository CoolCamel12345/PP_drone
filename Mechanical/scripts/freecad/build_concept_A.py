"""Concept A - Compact Tactical. PRELIMINARY concept geometry (simpler parametric model).
freecadcmd build_concept_A.py"""
import sys
sys.path.insert(0, "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/scripts/freecad")
from ppd_common import *

A_PARAMS = HW_PARAMS + [
    ("m3_tap_d", 2.9, "mm", "ASSUMPTION: thread-forming hole for M3 into PLA boss (unverified)"),
    ("motor_xy", 45.25, "mm", "SPEC: motor |x|=|y| (128 mm diagonal)"),
    ("body_L", 104.0, "mm", "DEVIATION from spec 86: battery 64 + FC 32 + walls must fit in line"),
    ("body_W", 48.0, "mm", "DEVIATION from spec 46: boss/wall clearance around battery drawer"),
    ("nose_hw", 16.0, "mm", "nose half-width"),
    ("nose_x", 42.0, "mm", "x where nose widens to full width"),
    ("tail_c", 4.0, "mm", "tail chamfer"),
    ("wall", 2.4, "mm", ""),
    ("floor_t", 2.0, "mm", ""),
    ("lo_h", 14.0, "mm", "lower shell height"),
    ("up_h", 16.0, "mm", "upper shell height (body total 30, spec)"),
    ("arm_t", 5.0, "mm", "SPEC: integral arm thickness"),
    ("root_xy", 27.0, "mm", "arm root centre |x|=|y|"),
    ("w0", 6.0, "mm", "arm half-width at root (spec 12 wide)"),
    ("w1", 4.0, "mm", "arm half-width at tip (spec 8 wide)"),
    ("seat_d", 22.0, "mm", "motor pad diameter"),
    ("boss_d", 14.0, "mm", ""),
    ("boss_h", 2.0, "mm", ""),
    ("bore_d", 7.0, "mm", "PLACEHOLDER motor relief"),
    ("foot_d", 9.0, "mm", "integral foot diameter"),
    ("foot_xy", 38.0, "mm", "foot |x|=|y|"),
    ("foot_h", 23.0, "mm", "foot length below arm underside"),
    ("fc_x", 31.0, "mm", "FC stack centre x"),
    ("fc_post_h", 3.0, "mm", ""),
    ("fc_post_d", 5.0, "mm", ""),
    ("boss_xy_y", 21.0, "mm", "shell screw boss |y|"),
    ("shell_boss_d", 6.0, "mm", ""),
    ("open_w", "battery_W+2*batt_clear+1", "mm", "drawer opening width"),
    ("tray_in", "battery_W/2+0.5", "mm", "drawer tray inner half-width"),
    ("tray_wall", 2.4, "mm", ""),
    ("tray_h", 8.0, "mm", ""),
    ("tray_L", "battery_L+1", "mm", ""),
    ("cap_t", 3.0, "mm", ""),
    ("cap_h", 22.2, "mm", "drawer cap height (spans lower+upper shell parting line)"),
    ("z_drawer", 2.4, "mm", "global z of drawer floor underside"),
    ("z_up", "lo_h", "mm", "global z of upper shell"),
    ("z_arm_top", "lo_h", "mm", ""),
    ("z_motor", "lo_h+boss_h", "mm", ""),
    ("z_prop", "z_motor+motor_h+prop_gap", "mm", ""),
    ("batt_x", "-body_L/2+cap_t+battery_L/2+0.5", "mm", "battery centre x"),
    ("z_batt", "z_drawer+floor_t+0.4", "mm", ""),
    ("z_fc", "floor_t+fc_post_h", "mm", ""),
]
ctx = Ctx("PPDrone_Concept_A", A_PARAMS)
doc = ctx.doc


def outline():
    return [("body_L/2", "-nose_hw"), ("body_L/2", "nose_hw"), ("nose_x", "body_W/2"), ("-(body_L/2-tail_c)", "body_W/2"),
            ("-body_L/2", "body_W/2-tail_c"), ("-body_L/2", "-(body_W/2-tail_c)"), ("-(body_L/2-tail_c)", "-body_W/2"), ("nose_x", "-body_W/2")]


s = "fc_pattern/2"
fcp = [("fc_x+" + s, s), ("fc_x-" + s, s), ("fc_x-" + s, "-" + s), ("fc_x+" + s, "-" + s)]
bosspts = [(bx, by + "boss_xy_y") for bx in ("6", "-30") for by in ("", "-")]

# ---------------- Lower shell with integral arms and feet ----------------
lo = make_body(ctx, "ShellLower", "ShellLower")
sk = mk_sketch(ctx, lo, "Sk_outline")
add_polygon(ctx, sk, "out", outline())
pad(ctx, lo, sk, "lo_h", "Pad_shell")
sk = mk_sketch(ctx, lo, "Sk_cavity", z="lo_h")
add_polygon(ctx, sk, "cav", [("body_L/2-wall", "-(nose_hw-wall)"), ("body_L/2-wall", "nose_hw-wall"), ("nose_x", "body_W/2-wall"),
                              ("-(body_L/2-tail_c)", "body_W/2-wall"), ("-(body_L/2-wall)", "body_W/2-wall-tail_c"),
                              ("-(body_L/2-wall)", "-(body_W/2-wall-tail_c)"), ("-(body_L/2-tail_c)", "-(body_W/2-wall)"), ("nose_x", "-(body_W/2-wall)")])
pocket(ctx, lo, sk, "Pocket_cavity", length="lo_h-floor_t")
sk = mk_sketch(ctx, lo, "Sk_bosses", z="floor_t")
add_circles(ctx, sk, "bs", bosspts, "shell_boss_d")
pad(ctx, lo, sk, "lo_h-floor_t", "Pad_bosses")
sk = mk_sketch(ctx, lo, "Sk_bossholes", z="lo_h")
add_circles(ctx, sk, "bh", bosspts, "m3_tap_d")
pocket(ctx, lo, sk, "Pocket_bossholes", length="lo_h-floor_t-1")
sk = mk_sketch(ctx, lo, "Sk_fcposts", z="floor_t")
add_circles(ctx, sk, "fp", fcp, "fc_post_d")
pad(ctx, lo, sk, "fc_post_h", "Pad_fcposts")
sk = mk_sketch(ctx, lo, "Sk_fcholes", z="floor_t+fc_post_h")
add_circles(ctx, sk, "fh", fcp, "m2_clear_d")
pocket(ctx, lo, sk, "Pocket_fcholes", length="fc_post_h")
sk = mk_sketch(ctx, lo, "Sk_open", plane="YZ", z="-body_L/2")
add_rect(ctx, sk, "op", 0, "(z_drawer+lo_h)/2", "open_w", "lo_h-z_drawer")
pocket(ctx, lo, sk, "Pocket_opening", length=6, mid=True)
R = 0.70711
for nm, sx, sy in (("FL", 1, 1), ("FR", 1, -1), ("RR", -1, -1), ("RL", -1, 1)):
    sg = lambda v, k=1: ("-" if k < 0 else "") + v
    X = lambda e: ("-" if sx < 0 else "") + "(" + e + ")"
    Y = lambda e: ("-" if sy < 0 else "") + "(" + e + ")"
    sk = mk_sketch(ctx, lo, "Sk_arm" + nm, z="lo_h-arm_t")
    add_polygon(ctx, sk, "arm" + nm, [
        (X("root_xy-w0*0.70711"), Y("root_xy+w0*0.70711")), (X("root_xy+w0*0.70711"), Y("root_xy-w0*0.70711")),
        (X("motor_xy+w1*0.70711"), Y("motor_xy-w1*0.70711")), (X("motor_xy-w1*0.70711"), Y("motor_xy+w1*0.70711"))])
    pad(ctx, lo, sk, "arm_t", "Pad_arm" + nm)
    sk = mk_sketch(ctx, lo, "Sk_seat" + nm, z="lo_h-arm_t")
    add_circles(ctx, sk, "seat" + nm, [(X("motor_xy"), Y("motor_xy"))], "seat_d")
    pad(ctx, lo, sk, "arm_t", "Pad_seat" + nm)
    sk = mk_sketch(ctx, lo, "Sk_boss" + nm, z="lo_h")
    add_circles(ctx, sk, "boss" + nm, [(X("motor_xy"), Y("motor_xy"))], "boss_d")
    pad(ctx, lo, sk, "boss_h", "Pad_boss" + nm)
    sk = mk_sketch(ctx, lo, "Sk_bore" + nm, z="lo_h+boss_h")
    q = "motor_pattern/2"
    add_circles(ctx, sk, "bore" + nm, [(X("motor_xy"), Y("motor_xy"))], "bore_d")
    pocket(ctx, lo, sk, "Pocket_bore" + nm, length="arm_t+boss_h")
    sk = mk_sketch(ctx, lo, "Sk_m2" + nm, z="lo_h+boss_h")
    add_circles(ctx, sk, "m2" + nm, [(X("motor_xy+" + q), Y("motor_xy+" + q)), (X("motor_xy-" + q), Y("motor_xy+" + q)),
                                     (X("motor_xy-" + q), Y("motor_xy-" + q)), (X("motor_xy+" + q), Y("motor_xy-" + q))], "m2_clear_d")
    pocket(ctx, lo, sk, "Pocket_m2" + nm, length="arm_t+boss_h")
    sk = mk_sketch(ctx, lo, "Sk_foot" + nm, z="lo_h-arm_t")
    add_circles(ctx, sk, "foot" + nm, [(X("foot_xy"), Y("foot_xy"))], "foot_d")
    pad(ctx, lo, sk, "foot_h", "Pad_foot" + nm, reverse=True)

# ---------------- Upper shell ----------------
up = make_body(ctx, "ShellUpper", "ShellUpper")
sk = mk_sketch(ctx, up, "Sk_outline")
add_polygon(ctx, sk, "out", outline())
pad(ctx, up, sk, "up_h", "Pad_shell")
chamfer_top_edges(ctx, up, 1.5, "Chamfer_top", zmin=ctx.P["up_h"])
sk = mk_sketch(ctx, up, "Sk_cavity")
add_polygon(ctx, sk, "cav", [("body_L/2-wall", "-(nose_hw-wall)"), ("body_L/2-wall", "nose_hw-wall"), ("nose_x", "body_W/2-wall"),
                              ("-(body_L/2-tail_c)", "body_W/2-wall"), ("-(body_L/2-wall)", "body_W/2-wall-tail_c"),
                              ("-(body_L/2-wall)", "-(body_W/2-wall-tail_c)"), ("-(body_L/2-tail_c)", "-(body_W/2-wall)"), ("nose_x", "-(body_W/2-wall)")])
pocket(ctx, up, sk, "Pocket_cavity", length="up_h-wall", reverse=True)
sk = mk_sketch(ctx, up, "Sk_bosses")
add_circles(ctx, sk, "ub", bosspts, "shell_boss_d")
pad(ctx, up, sk, "up_h-wall", "Pad_bosses")
sk = mk_sketch(ctx, up, "Sk_bossholes", z="up_h")
add_circles(ctx, sk, "uh", bosspts, "m3_clear_d")
pocket(ctx, up, sk, "Pocket_bossholes", length="up_h")
sk = mk_sketch(ctx, up, "Sk_open", plane="YZ", z="-body_L/2")
add_rect(ctx, sk, "op", 0, "(24.8-lo_h)/2", "open_w", "24.8-lo_h")
pocket(ctx, up, sk, "Pocket_opening", length=6, mid=True)
sk = mk_sketch(ctx, up, "Sk_vents", z="up_h")
for k, xv in enumerate(("-24", "-18", "-12")):
    add_rect(ctx, sk, "vent%d" % k, xv, 0, 3.0, 20)
for k, xv in enumerate(("30", "36")):
    add_rect(ctx, sk, "fvent%d" % k, xv, 0, 3.0, 14)
pocket(ctx, up, sk, "Pocket_vents", length="wall")

# ---------------- Battery drawer ----------------
dr = make_body(ctx, "BatteryDrawer", "BatteryDrawer")
sk = mk_sketch(ctx, dr, "Sk_cap", plane="YZ")
add_rect(ctx, sk, "cap", 0, "cap_h/2", "open_w-0.4", "cap_h")
pad(ctx, dr, sk, "cap_t", "Pad_cap")
sk = mk_sketch(ctx, dr, "Sk_tray", plane="YZ", z="cap_t")
add_polygon(ctx, sk, "tray", [("-(tray_in+tray_wall)", 0), ("tray_in+tray_wall", 0), ("tray_in+tray_wall", "tray_h"), ("tray_in", "tray_h"),
                              ("tray_in", "floor_t"), ("-tray_in", "floor_t"), ("-tray_in", "tray_h"), ("-(tray_in+tray_wall)", "tray_h")])
pad(ctx, dr, sk, "tray_L", "Pad_tray")
sk = mk_sketch(ctx, dr, "Sk_cut", plane="YZ")
add_rect(ctx, sk, "grip", 0, "cap_h-4", 14, 4)
pocket(ctx, dr, sk, "Pocket_grip", length="cap_t", reverse=True)

disc = prop_disc(ctx); motor = motor_placeholder(ctx); batt = battery_placeholder(ctx); fc = fc_placeholder(ctx)
doc.recompute()

asm = doc.addObject("App::Part", "Assembly")
asm.Label = "PPDrone_Concept_A_Assembly"
sgn = lambda s: "" if s > 0 else "-"
make_link(ctx, asm, lo, "ShellLower", (0, 0, 0))
make_link(ctx, asm, up, "ShellUpper", (0, 0, "z_up"))
make_link(ctx, asm, dr, "BatteryDrawer", ("-body_L/2", 0, "z_drawer"))
for nm, sx, sy in (("FL", 1, 1), ("FR", 1, -1), ("RR", -1, -1), ("RL", -1, 1)):
    make_link(ctx, asm, motor, "PLACEHOLDER_Motor_" + nm, (sgn(sx) + "motor_xy", sgn(sy) + "motor_xy", "z_motor"), 0)
    make_link(ctx, asm, disc, "PROPDISC_" + nm, (sgn(sx) + "motor_xy", sgn(sy) + "motor_xy", "z_prop"), 0)
make_link(ctx, asm, batt, "PLACEHOLDER_Battery", ("batt_x", 0, "z_batt"))
make_link(ctx, asm, fc, "PLACEHOLDER_FC_Stack", ("fc_x", 0, "z_fc"))
doc.recompute()
finish(ctx, "A", "concept_A_compact_tactical", [lo, up, dr], asm)
