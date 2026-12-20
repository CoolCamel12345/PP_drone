"""Concept B - Modular Industrial. PRELIMINARY concept geometry (not released, not analysed).
freecadcmd build_concept_B.py"""
import sys
sys.path.insert(0, "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/scripts/freecad")
from ppd_common import *

B_PARAMS = HW_PARAMS + [
    ("motor_xy", 46.7, "mm", "SPEC: motor |x|=|y| (132 mm diagonal)"),
    ("motor_r", "motor_xy*sqrt(2)", "mm", "derived: motor radius from body centre"),
    ("plate_t", 3.0, "mm", "SPEC: plate thickness"),
    ("plate_L", 64.0, "mm", "SPEC: plate length (= battery_L, battery slides through open ends)"),
    ("plate_W", 64.0, "mm", "DEVIATION from spec 46: widened so arm clamp posts clear battery bay"),
    ("plate_chamf", 3.0, "mm", "style chamfer on plate corners"),
    ("bay_gap", "battery_H+1", "mm", "ASSUMPTION: plate spacing = battery_H + 1 mm (spec 20 mm)"),
    ("clamp_r", 34.0, "mm", "arm clamp-centre radius from body centre (arm local origin)"),
    ("post_sp", 8.0, "mm", "arm clamp post spacing along arm"),
    ("post_d", 7.0, "mm", "arm clamp post / plate standoff diameter (M3 bolt)"),
    ("arm_w", 12.0, "mm", "SPEC: arm width"),
    ("arm_t", 6.0, "mm", "SPEC: arm thickness"),
    ("arm_u0", "-post_sp/2", "mm", "arm root start along arm axis"),
    ("arm_u1", -1.0, "mm", "arm full-width start"),
    ("motor_u", "motor_r-clamp_r", "mm", "motor axis position along arm from clamp origin"),
    ("arm_tip_chamf", 4.0, "mm", ""),
    ("cass_L", 26.0, "mm", "motor cassette length along arm"),
    ("cass_W", 16.0, "mm", "motor cassette width"),
    ("cass_t", 3.0, "mm", "cassette base thickness"),
    ("cass_bolt_sp", 19.0, "mm", "cassette-to-arm M3 bolt spacing"),
    ("arm_u_end", "motor_u+cass_L/2+1", "mm", "arm tip"),
    ("boss_d", 14.0, "mm", "motor seat boss diameter"),
    ("boss_h", 2.0, "mm", "motor seat boss height"),
    ("bore_d", 7.0, "mm", "motor shaft/bell relief bore (PLACEHOLDER)"),
    ("slot_w", 4.0, "mm", "arm lightening slot width"),
    ("rail_w", 2.0, "mm", "battery cradle rail width"),
    ("rail_h", 4.0, "mm", "battery cradle rail height"),
    ("rail_L", 56.0, "mm", ""),
    ("strap_x", 22.0, "mm", "battery strap slot x position"),
    ("strap_L", 16.0, "mm", ""),
    ("strap_w", 3.0, "mm", ""),
    ("fc_post_h", 3.0, "mm", "FC standoff height"),
    ("fc_post_d", 5.0, "mm", ""),
    ("hatch_half", 18.0, "mm", "hatch octagon half-width"),
    ("hatch_L", 34.0, "mm", "hatch octagon diagonal line |x|+|y|"),
    ("hatch_wall", 1.6, "mm", ""),
    ("hatch_h", "fc_post_h+fc_stack_h+hatch_wall", "mm", "hatch height"),
    ("hatch_ear_t", 3.0, "mm", ""),
    ("hatch_lug_y", 24.0, "mm", "hatch M3 lug y position"),
    ("skid_L", 96.0, "mm", "bolt-on skid length"),
    ("skid_t", 5.0, "mm", ""),
    ("skid_H", 22.0, "mm", "skid overall height"),
    ("skid_w", 8.0, "mm", "skid width (Y)"),
    ("skid_up_x", 14.0, "mm", "skid upright x position"),
    ("skid_up_w", 10.0, "mm", ""),
    ("skid_y", 27.0, "mm", "skid y offset from centreline"),
    ("z_bplate", "-(bay_gap/2+plate_t)", "mm", "global z: bottom plate underside"),
    ("z_arm", "-bay_gap/2", "mm", "global z: arm underside"),
    ("z_cass", "z_arm+arm_t", "mm", ""),
    ("z_motor", "z_cass+cass_t+boss_h", "mm", ""),
    ("z_prop", "z_motor+motor_h+prop_gap", "mm", "prop disc plane"),
    ("z_tplate", "bay_gap/2", "mm", ""),
    ("z_fc", "z_tplate+plate_t+fc_post_h", "mm", ""),
    ("z_skid", "z_bplate-skid_H", "mm", ""),
]
import traceback
ctx = Ctx("PPDrone_Concept_B", B_PARAMS)
doc = ctx.doc


def octa(hx, hy, c):
    a = "(%s-(%s))" % (hy, c)
    b = "(%s-(%s))" % (hx, c)
    return [(hx, "-" + a), (hx, a), (b, hy), ("-" + b, hy), ("-" + hx, a), ("-" + hx, "-" + a),
            ("-" + b, "-" + hy), (b, "-" + hy)]


def post_xy():
    pts = []
    for sx in (1, -1):
        for sy in (1, -1):
            for k in (-1, 1):
                v = "(clamp_r%spost_sp/2)*0.70711" % ("+" if k > 0 else "-")
                pts.append((("-" if sx < 0 else "") + v, ("-" if sy < 0 else "") + v))
    return pts


# ---------------- Bottom plate ----------------
bp = make_body(ctx, "BottomPlate", "BottomPlate")
sk = mk_sketch(ctx, bp, "Sk_plan")
add_polygon(ctx, sk, "out", octa("plate_L/2", "plate_W/2", "plate_chamf"))
add_circles(ctx, sk, "arm_bolt", post_xy(), "m3_clear_d")
add_circles(ctx, sk, "skid_bolt", [("skid_up_x", "skid_y"), ("-skid_up_x", "skid_y"), ("skid_up_x", "-skid_y"), ("-skid_up_x", "-skid_y")], "m3_clear_d")
add_rect(ctx, sk, "strapA", "strap_x", 0, "strap_w", "strap_L")
add_rect(ctx, sk, "strapB", "-strap_x", 0, "strap_w", "strap_L")
pad(ctx, bp, sk, "plate_t", "Pad_plate")
sk = mk_sketch(ctx, bp, "Sk_rails", z="plate_t")
yr = "battery_W/2+1+rail_w/2"
add_rect(ctx, sk, "railL", 0, yr, "rail_L", "rail_w")
add_rect(ctx, sk, "railR", 0, "-(" + yr + ")", "rail_L", "rail_w")
pad(ctx, bp, sk, "rail_h", "Pad_rails")

# ---------------- Top plate ----------------
tp = make_body(ctx, "TopPlate", "TopPlate")
sk = mk_sketch(ctx, tp, "Sk_plan")
add_polygon(ctx, sk, "out", octa("plate_L/2", "plate_W/2", "plate_chamf"))
add_circles(ctx, sk, "arm_bolt", post_xy(), "m3_clear_d")
add_circles(ctx, sk, "hatch_bolt", [(0, "hatch_lug_y"), (0, "-hatch_lug_y")], "m3_clear_d")
add_rect(ctx, sk, "strapA", "strap_x", 0, "strap_w", "strap_L")
add_rect(ctx, sk, "strapB", "-strap_x", 0, "strap_w", "strap_L")
pad(ctx, tp, sk, "plate_t", "Pad_plate")
s = "fc_pattern/2"
fcp = [(s, s), ("-" + s, s), ("-" + s, "-" + s), (s, "-" + s)]
sk = mk_sketch(ctx, tp, "Sk_fcposts", z="plate_t")
add_circles(ctx, sk, "fcpost", fcp, "fc_post_d")
pad(ctx, tp, sk, "fc_post_h", "Pad_fcposts")
sk = mk_sketch(ctx, tp, "Sk_fcholes", z="plate_t+fc_post_h")
add_circles(ctx, sk, "fchole", fcp, "m2_clear_d")
pocket(ctx, tp, sk, "Pocket_fcholes", length="fc_post_h+plate_t")

# ---------------- Hatch ----------------
ha = make_body(ctx, "Hatch", "Hatch")
sk = mk_sketch(ctx, ha, "Sk_outer")
add_polygon(ctx, sk, "out", octa("hatch_half", "hatch_half", "2*hatch_half-hatch_L"))
pad(ctx, ha, sk, "hatch_h", "Pad_shell")
sk = mk_sketch(ctx, ha, "Sk_cavity")
add_polygon(ctx, sk, "cav", octa("(hatch_half-hatch_wall)", "(hatch_half-hatch_wall)",
                                  "2*(hatch_half-hatch_wall)-(hatch_L-hatch_wall*1.41421)"))
pocket(ctx, ha, sk, "Pocket_cavity", length="hatch_h-hatch_wall", reverse=True)
sk = mk_sketch(ctx, ha, "Sk_ears")
add_rect(ctx, sk, "earA", 0, "(hatch_half-1+hatch_lug_y+5)/2", 10, "hatch_lug_y+5-hatch_half+1")
add_rect(ctx, sk, "earB", 0, "-(hatch_half-1+hatch_lug_y+5)/2", 10, "hatch_lug_y+5-hatch_half+1")
pad(ctx, ha, sk, "hatch_ear_t", "Pad_ears")
sk = mk_sketch(ctx, ha, "Sk_earholes", z="hatch_ear_t")
add_circles(ctx, sk, "earhole", [(0, "hatch_lug_y"), (0, "-hatch_lug_y")], "m3_clear_d")
pocket(ctx, ha, sk, "Pocket_earholes", length="hatch_ear_t")
sk = mk_sketch(ctx, ha, "Sk_vents", z="hatch_h")
for k, xv in enumerate(("-7", "0", "7")):
    add_rect(ctx, sk, "vent%d" % k, xv, 0, 2.4, 16)
pocket(ctx, ha, sk, "Pocket_vents", length="hatch_wall")

# ---------------- Arm (4x identical) ----------------
arm = make_body(ctx, "Arm", "Arm")
sk = mk_sketch(ctx, arm, "Sk_plan")
rw = "post_d"
add_polygon(ctx, sk, "arm", [
    ("arm_u0", "-post_d/2"), ("arm_u1", "-arm_w/2"), ("arm_u_end-arm_tip_chamf", "-arm_w/2"),
    ("arm_u_end", "-arm_w/2+arm_tip_chamf"), ("arm_u_end", "arm_w/2-arm_tip_chamf"),
    ("arm_u_end-arm_tip_chamf", "arm_w/2"), ("arm_u1", "arm_w/2"), ("arm_u0", "post_d/2")])
add_circles(ctx, sk, "cass_bolt", [("motor_u-cass_bolt_sp/2", 0), ("motor_u+cass_bolt_sp/2", 0)], "m3_clear_d")
pad(ctx, arm, sk, "arm_t", "Pad_plan")
fillet_vertical(ctx, arm, 1.5, "Fillet_tip", filt=lambda e: abs(e.CenterOfMass.y) > 1.9 and e.CenterOfMass.x > ctx.P["arm_u_end"] - 5)
sk = mk_sketch(ctx, arm, "Sk_posts")
add_circles(ctx, sk, "post", [("-post_sp/2", 0), ("post_sp/2", 0)], "post_d")
pad(ctx, arm, sk, "bay_gap", "Pad_posts")
sk = mk_sketch(ctx, arm, "Sk_postbolt", z="bay_gap")
add_circles(ctx, sk, "pbolt", [("-post_sp/2", 0), ("post_sp/2", 0)], "m3_clear_d")
pocket(ctx, arm, sk, "Pocket_postbolt", mid=True)
sk = mk_sketch(ctx, arm, "Sk_slot", z="arm_t")
add_rect(ctx, sk, "slot", "(post_sp/2+post_d/2+2+motor_u-cass_L/2-2)/2", 0,
         "motor_u-cass_L/2-2-(post_sp/2+post_d/2+2)", "slot_w")
pocket(ctx, arm, sk, "Pocket_slot", length="arm_t")

# ---------------- Motor cassette (4x) ----------------
ca = make_body(ctx, "Cassette", "MotorCassette")
sk = mk_sketch(ctx, ca, "Sk_base")
add_rect(ctx, sk, "base", 0, 0, "cass_L", "cass_W")
add_circles(ctx, sk, "cb", [("-cass_bolt_sp/2", 0), ("cass_bolt_sp/2", 0)], "m3_clear_d")
pad(ctx, ca, sk, "cass_t", "Pad_base")
fillet_vertical(ctx, ca, 3, "Fillet_corners", filt=lambda e: abs(e.CenterOfMass.x) > ctx.P["cass_L"] / 2 - 1)
sk = mk_sketch(ctx, ca, "Sk_boss", z="cass_t")
add_circles(ctx, sk, "boss", [(0, 0)], "boss_d")
pad(ctx, ca, sk, "boss_h", "Pad_boss")
sk = mk_sketch(ctx, ca, "Sk_bore", z="cass_t+boss_h")
add_circles(ctx, sk, "bore", [(0, 0)], "bore_d")
pocket(ctx, ca, sk, "Pocket_bore", length="cass_t+boss_h")
sk = mk_sketch(ctx, ca, "Sk_m2", z="cass_t+boss_h")
q = "motor_pattern/2"
add_circles(ctx, sk, "m2", [(q, q), ("-" + q, q), ("-" + q, "-" + q), (q, "-" + q)], "m2_clear_d")
pocket(ctx, ca, sk, "Pocket_m2", length="cass_t+boss_h")

# ---------------- Skid (2x) ----------------
sd = make_body(ctx, "Skid", "Skid")
sk = mk_sketch(ctx, sd, "Sk_profile", plane="XZ")
h = "skid_up_w/2"
add_polygon(ctx, sk, "skid", [
    ("-skid_L/2+4", 0), ("skid_L/2-4", 0), ("skid_L/2", "skid_t"),
    ("skid_up_x+" + h, "skid_t"), ("skid_up_x+" + h, "skid_H"), ("skid_up_x-" + h, "skid_H"),
    ("skid_up_x-" + h, "skid_t"), ("-skid_up_x+" + h, "skid_t"), ("-skid_up_x+" + h, "skid_H"),
    ("-skid_up_x-" + h, "skid_H"), ("-skid_up_x-" + h, "skid_t"), ("-skid_L/2", "skid_t")])
pad(ctx, sd, sk, "skid_w", "Pad_profile", mid=True)
sk = mk_sketch(ctx, sd, "Sk_bolts", z="skid_H")
add_circles(ctx, sk, "sb", [("skid_up_x", 0), ("-skid_up_x", 0)], "m3_clear_d")
pocket(ctx, sd, sk, "Pocket_bolts", mid=True)

# ---------------- Placeholders ----------------
disc = prop_disc(ctx)
motor = motor_placeholder(ctx)
batt = battery_placeholder(ctx)
fc = fc_placeholder(ctx)
doc.recompute()

# ---------------- Assembly ----------------
asm = doc.addObject("App::Part", "Assembly")
asm.Label = "PPDrone_Concept_B_Assembly"
quad = [("FL", 1, 1, 45), ("FR", 1, -1, -45), ("RR", -1, -1, -135), ("RL", -1, 1, 135)]
sgn = lambda s: "" if s > 0 else "-"
make_link(ctx, asm, bp, "BottomPlate", (0, 0, "z_bplate"))
make_link(ctx, asm, tp, "TopPlate", (0, 0, "z_tplate"))
make_link(ctx, asm, ha, "Hatch", (0, 0, "z_tplate+plate_t"))
make_link(ctx, asm, sd, "Skid_L", (0, "skid_y", "z_skid"))
make_link(ctx, asm, sd, "Skid_R", (0, "-skid_y", "z_skid"))
for nm, sx, sy, ang in quad:
    make_link(ctx, asm, arm, "Arm_" + nm, (sgn(sx) + "clamp_r*0.70711", sgn(sy) + "clamp_r*0.70711", "z_arm"), ang)
    mxy = (sgn(sx) + "motor_xy", sgn(sy) + "motor_xy")
    make_link(ctx, asm, ca, "MotorCassette_" + nm, (mxy[0], mxy[1], "z_cass"), ang)
    make_link(ctx, asm, motor, "PLACEHOLDER_Motor_" + nm, (mxy[0], mxy[1], "z_motor"), ang)
    make_link(ctx, asm, disc, "PROPDISC_" + nm, (mxy[0], mxy[1], "z_prop"), 0)
make_link(ctx, asm, batt, "PLACEHOLDER_Battery", (0, 0, "-bay_gap/2"))
make_link(ctx, asm, fc, "PLACEHOLDER_FC_Stack", (0, 0, "z_fc"))
doc.recompute()
finish(ctx, "B", "concept_B_modular_industrial", [bp, tp, ha, arm, ca, sd], asm)
