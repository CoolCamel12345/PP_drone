"""Concept D - Protective / Robust. PRELIMINARY concept geometry (simpler parametric model).
freecadcmd build_concept_D.py"""
import sys
sys.path.insert(0, "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/scripts/freecad")
from ppd_common import *

D_PARAMS = HW_PARAMS + [
    ("m3_tap_d", 2.9, "mm", "ASSUMPTION thread-forming hole into PLA boss (unverified)"),
    ("motor_xy", 49.5, "mm", "SPEC: motor |x|=|y| (140 mm diagonal)"),
    ("motor_r", "motor_xy*sqrt(2)", "mm", ""),
    ("tub_hx", 46.0, "mm", "tub half length (spec body 92)"),
    ("tub_hy", 29.0, "mm", "tub half width (spec body 58)"),
    ("tub_c", 8.0, "mm", "corner chamfer"),
    ("tub_h", 24.0, "mm", "tub height"),
    ("lid_h", 16.0, "mm", "lid height (body total 40, spec)"),
    ("wall", 3.0, "mm", "armour wall"),
    ("floor_t", 3.0, "mm", ""),
    ("clamp_r", 57.0, "mm", "arm clamp-centre radius (arm local origin on diagonal)"),
    ("bolt_sp", 10.0, "mm", "arm/leg M3 bolt spacing"),
    ("ear_z0", 12.0, "mm", "ear bottom z (top = arm underside)"),
    ("ear_t", 8.0, "mm", ""),
    ("ear_a", 14.0, "mm", "ear half-length along diagonal"),
    ("ear_b", 10.0, "mm", "ear half-width"),
    ("arm_w", 14.0, "mm", "SPEC: arm width"),
    ("arm_t", 8.0, "mm", "SPEC: arm depth"),
    ("arm_u0", -9.0, "mm", ""),
    ("motor_u", "motor_r-clamp_r", "mm", ""),
    ("arm_u_end", "motor_u+13", "mm", ""),
    ("boss_d", 14.0, "mm", ""),
    ("boss_h", 2.0, "mm", ""),
    ("bore_d", 7.0, "mm", "PLACEHOLDER motor relief"),
    ("fin_h", 10.0, "mm", "gusset fin height"),
    ("fin_L", 16.0, "mm", "gusset fin length"),
    ("fin_t", 3.0, "mm", ""),
    ("fin_off", 4.0, "mm", "fin offset from arm axis"),
    ("guard_id", 83.5, "mm", "DEVIATION from spec 82: >=3 mm radial clearance to 76.5 prop"),
    ("guard_od", "guard_id+8", "mm", "ring wall 4 mm"),
    ("guard_h", 12.0, "mm", "guard ring height"),
    ("guard_post_h", 3.0, "mm", "guard post height above lid"),
    ("guard_post_d", 6.0, "mm", ""),
    ("gp_u", -42.7, "mm", "guard post u (guard frame)"),
    ("gp_v", 7.5, "mm", "guard post |v|"),
    ("roll_w", 8.0, "mm", "roll-bar width (X)"),
    ("roll_foot_y", 23.0, "mm", ""),
    ("fc_post_h", 3.0, "mm", ""),
    ("fc_post_d", 5.0, "mm", ""),
    ("leg_H", 46.0, "mm", "leg height"),
    ("leg_w", 8.0, "mm", "leg thickness"),
    ("brace_xy", 53.0, "mm", "cross-brace |x| (derived from leg geometry, see notes)"),
    ("brace_z0", 16.0, "mm", "cross-brace height above ground in leg frame"),
    ("brace_s", 6.0, "mm", "cross-brace section"),
    ("rail_L", 60.0, "mm", ""),
    ("rail_wall", 2.4, "mm", ""),
    ("lip_t", 2.4, "mm", ""),
    ("lip_in", 10.5, "mm", ""),
    ("cr_floor", 2.0, "mm", "cradle floor"),
    ("rail_ci", "battery_W/2+batt_clear", "mm", ""),
    ("rail_co", "rail_ci+rail_wall", "mm", ""),
    ("rail_depth", "cr_floor+battery_H+0.5+lip_t", "mm", ""),
    ("z_arm", "ear_z0+ear_t", "mm", "global z of arm underside"),
    ("z_arm_top", "z_arm+arm_t", "mm", ""),
    ("z_motor", "z_arm_top+boss_h", "mm", ""),
    ("z_prop", "z_motor+motor_h+prop_gap", "mm", ""),
    ("z_lid", "tub_h", "mm", ""),
    ("z_lid_top", "tub_h+lid_h", "mm", ""),
    ("z_guard", "z_lid_top", "mm", "guard local z=0 at lid top"),
    ("z_leg", "ear_z0-leg_H", "mm", "leg foot at this z (top pad at ear underside)"),
    ("z_fc", "floor_t+fc_post_h", "mm", ""),
    ("z_batt", "-lip_t-battery_H", "mm", ""),
]
ctx = Ctx("PPDrone_Concept_D", D_PARAMS)
doc = ctx.doc
P = ctx.P
# guard ring must straddle the prop plane (info only)
print("z_prop", P["z_prop"], "lid top", P["z_lid_top"])


def octa(hx, hy, c):
    a = "(%s-(%s))" % (hy, c)
    b = "(%s-(%s))" % (hx, c)
    return [(hx, "-" + a), (hx, a), (b, hy), ("-" + b, hy), ("-" + hx, a), ("-" + hx, "-" + a),
            ("-" + b, "-" + hy), (b, "-" + hy)]


def inner_oct(wall):
    return octa("(tub_hx-%s)" % wall, "(tub_hy-%s)" % wall, "(tub_c-0.586*%s)" % wall)


def quad(sx, sy, e):
    return ("-" if sx < 0 else "") + "(" + e + ")"


def arm_bolts():
    pts = []
    for sx in (1, -1):
        for sy in (1, -1):
            for k in "-+":
                v = "(clamp_r%sbolt_sp/2)*0.70711" % k
                pts.append((quad(sx, sy, v), quad(sy, sx, v)))
    return pts


s = "fc_pattern/2"
fcp = [(s, s), ("-" + s, s), ("-" + s, "-" + s), (s, "-" + s)]
guard_pts = [(sx_ * 1, sy_ * 1) for sx_ in (1, -1) for sy_ in (1, -1)]
gp = []
for sx_ in (1, -1):
    for sy_ in (1, -1):
        for (xa, ya) in (("motor_xy+0.70711*(gp_u)-0.70711*(gp_v)", "motor_xy+0.70711*(gp_u)+0.70711*(gp_v)"),
                         ("motor_xy+0.70711*(gp_u)+0.70711*(gp_v)", "motor_xy+0.70711*(gp_u)-0.70711*(gp_v)")):
            gp.append((quad(sx_, 0, xa), quad(sy_, 0, ya)))
gp = gp[0:2] + gp[2:4] + gp[4:6] + gp[6:8]
ear_cx = "(clamp_r-0*1)*0.70711"

# ---------------- Tub ----------------
tub = make_body(ctx, "Tub", "ArmourTub")
sk = mk_sketch(ctx, tub, "Sk_outline")
add_polygon(ctx, sk, "out", octa("tub_hx", "tub_hy", "tub_c"))
pad(ctx, tub, sk, "tub_h", "Pad_tub")
for nm, sx, sy in (("FL", 1, 1), ("FR", 1, -1), ("RR", -1, -1), ("RL", -1, 1)):
    sk = mk_sketch(ctx, tub, "Sk_ear" + nm, z="ear_z0")
    cx = "clamp_r*0.70711-5*0.70711"  # ear centred 5 mm inboard of clamp centre
    pts = []
    for (sg, tg) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts.append((quad(sx, sy, "(clamp_r-5)*0.70711+0.70711*(%d*ear_a-(%d)*ear_b)" % (sg, tg)),
                    quad(sy, sx, "(clamp_r-5)*0.70711+0.70711*(%d*ear_a+(%d)*ear_b)" % (sg, tg))))
    add_polygon(ctx, sk, "ear" + nm, pts)
    pad(ctx, tub, sk, "ear_t", "Pad_ear" + nm)
sk = mk_sketch(ctx, tub, "Sk_cavity", z="tub_h")
add_polygon(ctx, sk, "cav", inner_oct("wall"))
pocket(ctx, tub, sk, "Pocket_cavity", length="tub_h-floor_t")
sk = mk_sketch(ctx, tub, "Sk_bosses", z="floor_t")
add_circles(ctx, sk, "tb", [("38", 0), ("-38", 0)], 7)
pad(ctx, tub, sk, "tub_h-floor_t", "Pad_bosses")
sk = mk_sketch(ctx, tub, "Sk_bossholes", z="tub_h")
add_circles(ctx, sk, "tbh", [("38", 0), ("-38", 0)], "m3_tap_d")
pocket(ctx, tub, sk, "Pocket_bossholes", length="tub_h-floor_t-1")
sk = mk_sketch(ctx, tub, "Sk_fcposts", z="floor_t")
add_circles(ctx, sk, "fp", fcp, "fc_post_d")
pad(ctx, tub, sk, "fc_post_h", "Pad_fcposts")
sk = mk_sketch(ctx, tub, "Sk_fcholes", z="floor_t+fc_post_h")
add_circles(ctx, sk, "fh", fcp, "m2_clear_d")
pocket(ctx, tub, sk, "Pocket_fcholes", length="fc_post_h")
sk = mk_sketch(ctx, tub, "Sk_holes", z="ear_z0+ear_t")
add_circles(ctx, sk, "ab", arm_bolts(), "m3_clear_d")
pocket(ctx, tub, sk, "Pocket_armbolts", length="ear_t")
sk = mk_sketch(ctx, tub, "Sk_cradle", z="floor_t")
add_circles(ctx, sk, "cb", [(sx_ + "24", sy_ + "14.2") for sx_ in ("", "-") for sy_ in ("", "-")], "m3_clear_d")
pocket(ctx, tub, sk, "Pocket_cradlebolts", length="floor_t")

# ---------------- Lid ----------------
lid = make_body(ctx, "Lid", "ArmourLid")
sk = mk_sketch(ctx, lid, "Sk_outline")
add_polygon(ctx, sk, "out", octa("tub_hx", "tub_hy", "tub_c"))
pad(ctx, lid, sk, "lid_h", "Pad_lid")
chamfer_top_edges(ctx, lid, 2.0, "Chamfer_top", zmin=P["lid_h"])
sk = mk_sketch(ctx, lid, "Sk_cavity")
add_polygon(ctx, sk, "cav", inner_oct("wall"))
pocket(ctx, lid, sk, "Pocket_cavity", length="lid_h-wall", reverse=True)
sk = mk_sketch(ctx, lid, "Sk_bosses")
add_circles(ctx, sk, "lb", [("38", 0), ("-38", 0)], 7)
pad(ctx, lid, sk, "lid_h-wall", "Pad_bosses")
sk = mk_sketch(ctx, lid, "Sk_holes", z="lid_h")
add_circles(ctx, sk, "lh", [("38", 0), ("-38", 0)] + gp + [(0, "roll_foot_y"), (0, "-roll_foot_y")], "m3_clear_d")
pocket(ctx, lid, sk, "Pocket_holes", length="wall")
sk = mk_sketch(ctx, lid, "Sk_vents", z="lid_h")
for k, xv in enumerate(("-30", "-22", "22", "30")):
    add_rect(ctx, sk, "vent%d" % k, xv, 0, 3.0, 22)
pocket(ctx, lid, sk, "Pocket_vents", length="wall")

# ---------------- Roll bar ----------------
rb = make_body(ctx, "RollBar", "RollBar")
sk = mk_sketch(ctx, rb, "Sk_outer", plane="YZ")
add_polygon(ctx, sk, "ro", [("-26", 0), ("26", 0), ("18", 16), ("-18", 16)])
pad(ctx, rb, sk, "roll_w", "Pad_outer", mid=True)
sk = mk_sketch(ctx, rb, "Sk_inner", plane="YZ")
add_polygon(ctx, sk, "ri", [("-20", 0), ("20", 0), ("14", 10), ("-14", 10)])
pocket(ctx, rb, sk, "Pocket_inner", mid=True)
sk = mk_sketch(ctx, rb, "Sk_bolts")
add_circles(ctx, sk, "rbh", [(0, "roll_foot_y"), (0, "-roll_foot_y")], "m3_clear_d")
pocket(ctx, rb, sk, "Pocket_bolts", mid=True)

# ---------------- Arm (4x) ----------------
arm = make_body(ctx, "Arm", "DeepArm")
sk = mk_sketch(ctx, arm, "Sk_plan")
add_polygon(ctx, sk, "arm", [("arm_u0", "-arm_w/2"), ("arm_u_end-4", "-arm_w/2"), ("arm_u_end", "-arm_w/2+4"),
                              ("arm_u_end", "arm_w/2-4"), ("arm_u_end-4", "arm_w/2"), ("arm_u0", "arm_w/2")])
add_circles(ctx, sk, "ab", [("-bolt_sp/2", 0), ("bolt_sp/2", 0)], "m3_clear_d")
pad(ctx, arm, sk, "arm_t", "Pad_arm")
for k, (off, rev) in enumerate((("fin_off", False), ("-fin_off", True))):
    sk = mk_sketch(ctx, arm, "Sk_fin%d" % k, plane="XZ", z=off)
    add_polygon(ctx, sk, "fin%d" % k, [("arm_u0", "arm_t"), ("arm_u0+fin_L", "arm_t"), ("arm_u0", "arm_t+fin_h")])
    pad(ctx, arm, sk, "fin_t", "Pad_fin%d" % k, reverse=rev)
sk = mk_sketch(ctx, arm, "Sk_relief", z="arm_t")
add_circles(ctx, sk, "rel", [("bolt_sp/2+7", 0)], 5)
pocket(ctx, arm, sk, "Pocket_relief", length="arm_t")
sk = mk_sketch(ctx, arm, "Sk_boss", z="arm_t")
add_circles(ctx, sk, "boss", [("motor_u", 0)], "boss_d")
pad(ctx, arm, sk, "boss_h", "Pad_boss")
sk = mk_sketch(ctx, arm, "Sk_bore", z="arm_t+boss_h")
add_circles(ctx, sk, "bore", [("motor_u", 0)], "bore_d")
pocket(ctx, arm, sk, "Pocket_bore", length="arm_t+boss_h")
sk = mk_sketch(ctx, arm, "Sk_m2", z="arm_t+boss_h")
q = "motor_pattern/2"
add_circles(ctx, sk, "m2", [("motor_u+" + q, q), ("motor_u-" + q, q), ("motor_u-" + q, "-" + q), ("motor_u+" + q, "-" + q)], "m2_clear_d")
pocket(ctx, arm, sk, "Pocket_m2", length="arm_t+boss_h")

# ---------------- Prop guard (4x) ----------------
gd = make_body(ctx, "Guard", "PropGuard")
sk = mk_sketch(ctx, gd, "Sk_ring", z="guard_post_h")
add_circles(ctx, sk, "ringo", [(0, 0)], "guard_od")
add_circles(ctx, sk, "ringi", [(0, 0)], "guard_id")
pad(ctx, gd, sk, "guard_h", "Pad_ring")
sk = mk_sketch(ctx, gd, "Sk_posts")
add_circles(ctx, sk, "gpst", [("gp_u", "gp_v"), ("gp_u", "-gp_v")], "guard_post_d")
pad(ctx, gd, sk, "guard_post_h+1", "Pad_posts")
sk = mk_sketch(ctx, gd, "Sk_postbolts", z="guard_post_h")
add_circles(ctx, sk, "gpb", [("gp_u", "gp_v"), ("gp_u", "-gp_v")], "m3_clear_d")
pocket(ctx, gd, sk, "Pocket_postbolts", length="guard_post_h")

# ---------------- Leg (4x) and cross-brace (2x) ----------------
lg = make_body(ctx, "Leg", "TallLeg")
sk = mk_sketch(ctx, lg, "Sk_profile", plane="XZ")
add_polygon(ctx, sk, "leg", [("-9", "leg_H"), ("9", "leg_H"), ("34", 4), ("34", 0), ("14", 0), ("14", 4)])
pad(ctx, lg, sk, "leg_w", "Pad_leg", mid=True)
sk = mk_sketch(ctx, lg, "Sk_bolts", z="leg_H")
add_circles(ctx, sk, "lb", [("-bolt_sp/2", 0), ("bolt_sp/2", 0)], "m3_clear_d")
pocket(ctx, lg, sk, "Pocket_bolts", length="leg_H-4")
br = make_body(ctx, "Brace", "CrossBrace")
sk = mk_sketch(ctx, br, "Sk_bar")
add_rect(ctx, sk, "bar", 0, 0, "brace_s", "2*brace_xy+brace_s")
pad(ctx, br, sk, "brace_s", "Pad_bar")

# ---------------- Battery cradle ----------------
rc = make_body(ctx, "Cradle", "BatteryCradle")
sk = mk_sketch(ctx, rc, "Sk_outer", plane="YZ")
add_rect(ctx, sk, "ro", 0, "-rail_depth/2", "2*rail_co", "rail_depth")
pad(ctx, rc, sk, "rail_L", "Pad_outer", mid=True)
sk = mk_sketch(ctx, rc, "Sk_T", plane="YZ")
add_polygon(ctx, sk, "T", [("-lip_in", 0), ("lip_in", 0), ("lip_in", "-lip_t"), ("rail_ci", "-lip_t"), ("rail_ci", "-(rail_depth-cr_floor)"),
                            ("-rail_ci", "-(rail_depth-cr_floor)"), ("-rail_ci", "-lip_t"), ("-lip_in", "-lip_t")])
pocket(ctx, rc, sk, "Pocket_T", mid=True)
sk = mk_sketch(ctx, rc, "Sk_lipbolts")
add_circles(ctx, sk, "lb", [(sx_ + "24", sy_ + "14.2") for sx_ in ("", "-") for sy_ in ("", "-")], "m3_clear_d")
pocket(ctx, rc, sk, "Pocket_lipbolts", length="lip_t")

disc = prop_disc(ctx); motor = motor_placeholder(ctx); batt = battery_placeholder(ctx); fc = fc_placeholder(ctx)
doc.recompute()

asm = doc.addObject("App::Part", "Assembly")
asm.Label = "PPDrone_Concept_D_Assembly"
sgn = lambda s: "" if s > 0 else "-"
make_link(ctx, asm, tub, "ArmourTub", (0, 0, 0))
make_link(ctx, asm, lid, "ArmourLid", (0, 0, "z_lid"))
make_link(ctx, asm, rb, "RollBar", (0, 0, "z_lid_top"))
make_link(ctx, asm, rc, "BatteryCradle", (0, 0, 0))
for nm, sx, sy, ang in (("FL", 1, 1, 45), ("FR", 1, -1, -45), ("RR", -1, -1, -135), ("RL", -1, 1, 135)):
    make_link(ctx, asm, arm, "DeepArm_" + nm, (sgn(sx) + "clamp_r*0.70711", sgn(sy) + "clamp_r*0.70711", "z_arm"), ang)
    make_link(ctx, asm, lg, "TallLeg_" + nm, (sgn(sx) + "clamp_r*0.70711", sgn(sy) + "clamp_r*0.70711", "z_leg"), ang)
    mxy = (sgn(sx) + "motor_xy", sgn(sy) + "motor_xy")
    make_link(ctx, asm, gd, "PropGuard_" + nm, (mxy[0], mxy[1], "z_guard"), ang)
    make_link(ctx, asm, motor, "PLACEHOLDER_Motor_" + nm, (mxy[0], mxy[1], "z_motor"), 0)
    make_link(ctx, asm, disc, "PROPDISC_" + nm, (mxy[0], mxy[1], "z_prop"), 0)
make_link(ctx, asm, br, "CrossBrace_F", ("brace_xy", 0, "z_leg+brace_z0"))
make_link(ctx, asm, br, "CrossBrace_R", ("-brace_xy", 0, "z_leg+brace_z0"))
make_link(ctx, asm, batt, "PLACEHOLDER_Battery", (0, 0, "z_batt"))
make_link(ctx, asm, fc, "PLACEHOLDER_FC_Stack", (0, 0, "z_fc"))
doc.recompute()
finish(ctx, "D", "concept_D_protective_robust", [tub, lid, rb, arm, gd, lg, br, rc], asm)
