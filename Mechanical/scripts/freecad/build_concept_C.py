"""Concept C - Aerospace Minimalist. PRELIMINARY concept geometry (not released, not analysed).
freecadcmd build_concept_C.py"""
import math
import sys
sys.path.insert(0, "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/scripts/freecad")
from ppd_common import *

hw = [p for p in HW_PARAMS if p[0] != "batt_clear"] + [
    ("batt_clear", 1.5, "mm", "PLACEHOLDER (deviation: spec 3 mm) tight rail-clip fit; verify against delivered pack")]
C_PARAMS = hw + [
    ("motor_x", 52.0, "mm", "SPEC: stretched-X motor |x|"),
    ("motor_y", 43.0, "mm", "SPEC: stretched-X motor |y|"),
    ("root_x", 41.0, "mm", "arm root clamp centre |x| on spine"),
    ("root_y", 10.0, "mm", "arm root clamp centre |y| on spine"),
    ("arm_L", "sqrt((motor_x-root_x)*(motor_x-root_x)+(motor_y-root_y)*(motor_y-root_y))", "mm", "derived: root-to-motor distance"),
    ("cphi", "(motor_x-root_x)/arm_L", "-", "derived: arm direction cosine"),
    ("sphi", "(motor_y-root_y)/arm_L", "-", "derived: arm direction sine"),
    ("plate_t", 4.0, "mm", "spine plate thickness"),
    ("spine_L", 98.0, "mm", "SPEC: spine length"),
    ("spine_W", 40.0, "mm", "DEVIATION from spec 30: widened for battery rail-clip bolts"),
    ("nose_w", 28.0, "mm", "plate width at the ends"),
    ("taper_x", 35.0, "mm", "x where plate starts to taper"),
    ("win_L", 9.0, "mm", "lightening window length"),
    ("win_W", 6.0, "mm", "lightening window width"),
    ("arm_t", 5.0, "mm", "SPEC: blade arm thickness"),
    ("root_w", 9.0, "mm", "arm width at root (spec 10, reduced for FL/FR clearance)"),
    ("tip_w", 6.0, "mm", "SPEC: arm width at tip"),
    ("arm_u0", -8.0, "mm", "arm root start along arm axis"),
    ("bolt_sp", 8.0, "mm", "arm root M3 bolt spacing"),
    ("tip_pad_d", 22.0, "mm", "motor pad diameter at arm tip"),
    ("boss_d", 14.0, "mm", "motor seat boss diameter"),
    ("boss_h", 2.0, "mm", "motor seat boss height"),
    ("bore_d", 7.0, "mm", "motor relief bore (PLACEHOLDER)"),
    ("groove_w", 2.2, "mm", "fuller groove width on arm underside"),
    ("groove_d", 1.5, "mm", "fuller groove depth"),
    ("fc_post_h", 3.0, "mm", "FC standoff height"),
    ("fc_post_d", 5.0, "mm", ""),
    ("can_L", 70.0, "mm", "canopy length"),
    ("can_W", 36.0, "mm", "canopy width"),
    ("can_nose", 10.0, "mm", "canopy end chamfer"),
    ("can_wall", 1.6, "mm", ""),
    ("can_h", "fc_post_h+fc_stack_h+can_wall", "mm", "canopy height"),
    ("can_bolt_x", 29.0, "mm", "canopy M3 bolt |x|"),
    ("can_chamf", 1.2, "mm", "canopy top chamfer"),
    ("rail_L", 60.0, "mm", "battery rail-clip length"),
    ("floor_t", 2.0, "mm", ""),
    ("rail_wall", 2.4, "mm", ""),
    ("lip_t", 2.4, "mm", "rail-clip lip thickness"),
    ("lip_in", 10.5, "mm", "lip inner edge |y| (battery retained under lips)"),
    ("rail_ci", "battery_W/2+batt_clear", "mm", "cradle inner half-width"),
    ("rail_co", "rail_ci+rail_wall", "mm", ""),
    ("rail_depth", "floor_t+battery_H+0.5+lip_t", "mm", "cradle depth"),
    ("rail_bolt_x", 24.0, "mm", ""),
    ("rail_bolt_y", 14.2, "mm", "rail-clip bolt |y| (lip centre)"),
    ("loop_L", 88.0, "mm", "skid loop length"),
    ("loop_H", 27.0, "mm", "skid loop height"),
    ("loop_c", 9.0, "mm", "skid loop corner chamfer"),
    ("loop_bar", 5.0, "mm", "skid loop bar width"),
    ("loop_t", 5.0, "mm", "skid loop thickness (Y)"),
    ("loop_bolt_x", 16.0, "mm", ""),
    ("z_arm", "-arm_t", "mm", "global z of arm underside"),
    ("z_motor", "boss_h", "mm", "global z of motor base (arm top = plate underside z=0)"),
    ("z_prop", "z_motor+motor_h+prop_gap", "mm", ""),
    ("z_canopy", "plate_t", "mm", ""),
    ("z_fc", "plate_t+fc_post_h", "mm", ""),
    ("z_batt", "-lip_t-battery_H", "mm", "battery top rests under lips"),
    ("z_loop", "-(rail_wall+4)-(loop_H/2-loop_bar/2)", "mm", "loop centre z (top bar centre at z=-(wall+4)... ~ -6.5)"),
    ("loop_y", "rail_co+loop_t/2", "mm", ""),
]
ctx = Ctx("PPDrone_Concept_C", C_PARAMS)
doc = ctx.doc
phi = math.degrees(math.atan2(ctx.P["motor_y"] - ctx.P["root_y"], ctx.P["motor_x"] - ctx.P["root_x"]))


def octa(hx, hy, c):
    a = "(%s-(%s))" % (hy, c)
    b = "(%s-(%s))" % (hx, c)
    return [(hx, "-" + a), (hx, a), (b, hy), ("-" + b, hy), ("-" + hx, a), ("-" + hx, "-" + a),
            ("-" + b, "-" + hy), (b, "-" + hy)]


def arm_bolts():
    pts = []
    for sx in (1, -1):
        for sy in (1, -1):
            for k in ("-", "+"):
                u = "(%sbolt_sp/2)" % k
                pts.append((("-" if sx < 0 else "") + "(root_x+%s*cphi)" % u, ("-" if sy < 0 else "") + "(root_y+%s*sphi)" % u))
    return pts


# ---------------- Spine plate ----------------
sp = make_body(ctx, "SpinePlate", "SpinePlate")
sk = mk_sketch(ctx, sp, "Sk_plan")
add_polygon(ctx, sk, "out", [
    ("spine_L/2", "-nose_w/2"), ("spine_L/2", "nose_w/2"), ("taper_x", "spine_W/2"), ("-taper_x", "spine_W/2"),
    ("-spine_L/2", "nose_w/2"), ("-spine_L/2", "-nose_w/2"), ("-taper_x", "-spine_W/2"), ("taper_x", "-spine_W/2")])
add_circles(ctx, sk, "armbolt", arm_bolts(), "m3_clear_d")
add_circles(ctx, sk, "railbolt", [(sx + "rail_bolt_x", sy + "rail_bolt_y") for sx in ("", "-") for sy in ("", "-")], "m3_clear_d")
add_circles(ctx, sk, "canbolt", [("can_bolt_x", 0), ("-can_bolt_x", 0)], "m3_clear_d")
for k, (sx, sy) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
    add_rect(ctx, sk, "win%d" % k, ("" if sx > 0 else "-") + "23.5", ("" if sy > 0 else "-") + "8", "win_L", "win_W")
pad(ctx, sp, sk, "plate_t", "Pad_plate")
s = "fc_pattern/2"
fcp = [(s, s), ("-" + s, s), ("-" + s, "-" + s), (s, "-" + s)]
sk = mk_sketch(ctx, sp, "Sk_fcposts", z="plate_t")
add_circles(ctx, sk, "fcpost", fcp, "fc_post_d")
pad(ctx, sp, sk, "fc_post_h", "Pad_fcposts")
sk = mk_sketch(ctx, sp, "Sk_fcholes", z="plate_t+fc_post_h")
add_circles(ctx, sk, "fchole", fcp, "m2_clear_d")
pocket(ctx, sp, sk, "Pocket_fcholes", length="fc_post_h+plate_t")

# ---------------- Blade arm (4x) ----------------
arm = make_body(ctx, "Arm", "BladeArm")
sk = mk_sketch(ctx, arm, "Sk_blade")
add_polygon(ctx, sk, "blade", [("arm_u0", "-root_w/2"), ("arm_L", "-tip_w/2"), ("arm_L", "tip_w/2"), ("arm_u0", "root_w/2")])
add_circles(ctx, sk, "rb", [("-bolt_sp/2", 0), ("bolt_sp/2", 0)], "m3_clear_d")
pad(ctx, arm, sk, "arm_t", "Pad_blade")
sk = mk_sketch(ctx, arm, "Sk_tip")
add_circles(ctx, sk, "tip", [("arm_L", 0)], "tip_pad_d")
pad(ctx, arm, sk, "arm_t", "Pad_tip")
sk = mk_sketch(ctx, arm, "Sk_groove")
add_rect(ctx, sk, "gr", "(8+arm_L-13)/2", 0, "arm_L-13-8", "groove_w")
pocket(ctx, arm, sk, "Pocket_groove", length="groove_d", reverse=True)
sk = mk_sketch(ctx, arm, "Sk_boss", z="arm_t")
add_circles(ctx, sk, "boss", [("arm_L", 0)], "boss_d")
pad(ctx, arm, sk, "boss_h", "Pad_boss")
sk = mk_sketch(ctx, arm, "Sk_bore", z="arm_t+boss_h")
add_circles(ctx, sk, "bore", [("arm_L", 0)], "bore_d")
pocket(ctx, arm, sk, "Pocket_bore", length="arm_t+boss_h")
sk = mk_sketch(ctx, arm, "Sk_m2", z="arm_t+boss_h")
q = "motor_pattern/2"
add_circles(ctx, sk, "m2", [("arm_L+" + q, q), ("arm_L-" + q, q), ("arm_L-" + q, "-" + q), ("arm_L+" + q, "-" + q)], "m2_clear_d")
pocket(ctx, arm, sk, "Pocket_m2", length="arm_t+boss_h")

# ---------------- Canopy ----------------
cn = make_body(ctx, "Canopy", "Canopy")
sk = mk_sketch(ctx, cn, "Sk_outer")
add_polygon(ctx, cn_sk := sk, "can", [
    ("can_L/2", "-(can_W/2-can_nose)"), ("can_L/2", "can_W/2-can_nose"), ("can_L/2-can_nose", "can_W/2"),
    ("-(can_L/2-can_nose)", "can_W/2"), ("-can_L/2", "can_W/2-can_nose"), ("-can_L/2", "-(can_W/2-can_nose)"),
    ("-(can_L/2-can_nose)", "-can_W/2"), ("can_L/2-can_nose", "-can_W/2")])
pad(ctx, cn, sk, "can_h", "Pad_shell")
chamfer_top_edges(ctx, cn, "can_chamf", "can_h", zmin=ctx.P["can_h"])
sk = mk_sketch(ctx, cn, "Sk_cavity")
add_polygon(ctx, sk, "cav", [
    ("can_L/2-can_wall", "-(can_W/2-can_nose)"), ("can_L/2-can_wall", "can_W/2-can_nose"),
    ("can_L/2-can_nose", "can_W/2-can_wall"), ("-(can_L/2-can_nose)", "can_W/2-can_wall"),
    ("-(can_L/2-can_wall)", "can_W/2-can_nose"), ("-(can_L/2-can_wall)", "-(can_W/2-can_nose)"),
    ("-(can_L/2-can_nose)", "-(can_W/2-can_wall)"), ("can_L/2-can_nose", "-(can_W/2-can_wall)")])
pocket(ctx, cn, sk, "Pocket_cavity", length="can_h-can_wall", reverse=True)
sk = mk_sketch(ctx, cn, "Sk_bosses")
add_circles(ctx, sk, "cb", [("can_bolt_x", 0), ("-can_bolt_x", 0)], 7)
pad(ctx, cn, sk, "can_h-can_wall", "Pad_bosses")
sk = mk_sketch(ctx, cn, "Sk_canbolt", z="can_h-can_wall")
add_circles(ctx, sk, "cbh", [("can_bolt_x", 0), ("-can_bolt_x", 0)], "m3_clear_d")
pocket(ctx, cn, sk, "Pocket_canbolt", length="can_h-can_wall")
sk = mk_sketch(ctx, cn, "Sk_vents", z="can_h")
for k, xv in enumerate(("-9", "-3", "3", "9")):
    add_rect(ctx, sk, "vent%d" % k, xv, 0, 2.4, 16)
pocket(ctx, cn, sk, "Pocket_vents", length="can_wall")

# ---------------- Battery rail-clip ----------------
rc = make_body(ctx, "RailClip", "BatteryRailClip")
sk = mk_sketch(ctx, rc, "Sk_outer", plane="YZ")
add_rect(ctx, sk, "ro", 0, "-rail_depth/2", "2*rail_co", "rail_depth")
pad(ctx, rc, sk, "rail_L", "Pad_outer", mid=True)
sk = mk_sketch(ctx, rc, "Sk_T", plane="YZ")
add_polygon(ctx, sk, "T", [
    ("-lip_in", 0), ("lip_in", 0), ("lip_in", "-lip_t"), ("rail_ci", "-lip_t"), ("rail_ci", "-(rail_depth-floor_t)"),
    ("-rail_ci", "-(rail_depth-floor_t)"), ("-rail_ci", "-lip_t"), ("-lip_in", "-lip_t")])
pocket(ctx, rc, sk, "Pocket_T", mid=True)
sk = mk_sketch(ctx, rc, "Sk_lipbolts")
add_circles(ctx, sk, "lb", [(sx + "rail_bolt_x", sy + "rail_bolt_y") for sx in ("", "-") for sy in ("", "-")], "m3_clear_d")
pocket(ctx, rc, sk, "Pocket_lipbolts", length="lip_t")
sk = mk_sketch(ctx, rc, "Sk_windows", z="-(rail_depth-floor_t)")
for k, xv in enumerate(("-18", "0", "18")):
    add_rect(ctx, sk, "fw%d" % k, xv, 0, 14, 18)
pocket(ctx, rc, sk, "Pocket_windows", length="floor_t")
sk = mk_sketch(ctx, rc, "Sk_loopbolts", plane="XZ")
add_circles(ctx, sk, "lpb", [("loop_bolt_x", "-(rail_wall+4)"), ("-loop_bolt_x", "-(rail_wall+4)")], "m3_clear_d")
pocket(ctx, rc, sk, "Pocket_loopbolts", mid=True)

# ---------------- Skid loop (2x) ----------------
lp = make_body(ctx, "SkidLoop", "SkidLoop")
sk = mk_sketch(ctx, lp, "Sk_outer", plane="XZ")
add_polygon(ctx, sk, "lo", octa("loop_L/2", "loop_H/2", "loop_c"))
pad(ctx, lp, sk, "loop_t", "Pad_outer", mid=True)
sk = mk_sketch(ctx, lp, "Sk_inner", plane="XZ")
add_polygon(ctx, sk, "li", octa("(loop_L/2-loop_bar)", "(loop_H/2-loop_bar)", "(loop_c-0.586*loop_bar)"))
pocket(ctx, lp, sk, "Pocket_inner", mid=True)
sk = mk_sketch(ctx, lp, "Sk_bolts", plane="XZ")
add_circles(ctx, sk, "lb", [("loop_bolt_x", "loop_H/2-loop_bar/2"), ("-loop_bolt_x", "loop_H/2-loop_bar/2")], "m3_clear_d")
pocket(ctx, lp, sk, "Pocket_bolts", mid=True)

disc = prop_disc(ctx); motor = motor_placeholder(ctx); batt = battery_placeholder(ctx); fc = fc_placeholder(ctx)
doc.recompute()

asm = doc.addObject("App::Part", "Assembly")
asm.Label = "PPDrone_Concept_C_Assembly"
sgn = lambda s: "" if s > 0 else "-"
make_link(ctx, asm, sp, "SpinePlate", (0, 0, 0))
make_link(ctx, asm, cn, "Canopy", (0, 0, "z_canopy"))
make_link(ctx, asm, rc, "BatteryRailClip", (0, 0, 0))
make_link(ctx, asm, lp, "SkidLoop_L", (0, "loop_y", "z_loop"))
make_link(ctx, asm, lp, "SkidLoop_R", (0, "-loop_y", "z_loop"))
for nm, sx, sy, ang in [("FL", 1, 1, phi), ("FR", 1, -1, -phi), ("RR", -1, -1, phi - 180), ("RL", -1, 1, 180 - phi)]:
    make_link(ctx, asm, arm, "BladeArm_" + nm, (sgn(sx) + "root_x", sgn(sy) + "root_y", "z_arm"), ang)
    mxy = (sgn(sx) + "motor_x", sgn(sy) + "motor_y")
    make_link(ctx, asm, motor, "PLACEHOLDER_Motor_" + nm, (mxy[0], mxy[1], "z_motor"), 0)
    make_link(ctx, asm, disc, "PROPDISC_" + nm, (mxy[0], mxy[1], "z_prop"), 0)
make_link(ctx, asm, batt, "PLACEHOLDER_Battery", (0, 0, "z_batt"))
make_link(ctx, asm, fc, "PLACEHOLDER_FC_Stack", (0, 0, "z_fc"))
doc.recompute()
finish(ctx, "C", "concept_C_aerospace_minimalist", [sp, arm, cn, rc, lp], asm)
