"""Concept B assembly structure: instances, parents, joint frames (Params expressions), groups, explode offsets.
Joint frame convention: Fixed joint between parent and child; child_global = parent_global * P1 (P2 = identity,
child part-local origin is the mating origin). P1 translation = expressions over Params (in the PARENT part-local frame)."""
import math
from cb_params import PARAMS

K = "0.70710678"
BODY = {"CB01_BottomPlate": "BottomPlate", "CB02_TopPlate": "TopPlate", "CB03_Hatch": "Hatch", "CB04_Arm": "Arm",
        "CB05_MotorCassette": "MotorCassette", "CB06_ArmClampPlate": "ArmClampPlate", "CB07_LandingStrut": "LandingStrut",
        "CB08_Skid": "Skid", "CB09_BatteryTray": "BatteryTray", "PH01_Motor_XING2_1404": "Motor",
        "PH02_Prop_Hurricane3016": "Prop", "PH03_Battery_3S650": "Battery", "PH04_AIO_FC_26x26": "AIO_FC",
        "PH05_XT30_Lead": "XT30Lead", "PH06_Capacitor": "Capacitor"}
for f in ("HW_M3x6", "HW_M3x8", "HW_M3x10", "HW_M3x14", "HW_M3x20", "HW_M2x6"):
    BODY[f] = "Screw"
for f in ("HW_M3_Nut", "HW_M2_Nut"):
    BODY[f] = "Nut"

QUAD = [("FL", 1, 1, 45), ("FR", 1, -1, -45), ("RR", -1, -1, -135), ("RL", -1, 1, 135)]
sg = lambda s: "" if s > 0 else "-"


def param_env():
    env = {"sqrt": math.sqrt}
    for a, v, u, n in PARAMS:
        env[a] = eval(v, {"__builtins__": {}}, env) if isinstance(v, str) else float(v)
    return env


def instances():
    I = []

    def add(name, part, parent, pos, rotz=0.0, flip=False, group="Hardware", kind="part", expl=(0, 0, 0), note=""):
        I.append(dict(name=name, part=part, body=BODY[part], parent=parent, pos=[str(p) for p in pos], rotz=rotz,
                      flip=flip, group=group, kind=kind, expl=expl, note=note))

    # ground + chassis
    add("BottomPlate", "CB01_BottomPlate", None, (0, 0, "z_bplate"), group="Chassis", expl=(0, 0, 0))
    add("TopPlate", "CB02_TopPlate", "BottomPlate", (0, 0, "plate_t+arm_t"), group="Chassis", expl=(0, 0, 30))
    add("Hatch", "CB03_Hatch", "TopPlate", (0, 0, "plate_t"), group="Chassis", expl=(0, 0, 95))
    add("AIO_FC", "PH04_AIO_FC_26x26", "TopPlate", (0, 0, "plate_t+fc_post_h"), group="Electronics", kind="purchased", expl=(0, 0, 64))
    add("Capacitor", "PH06_Capacitor", "BottomPlate", (-4, 0, "plate_t"), group="Electronics", kind="purchased", expl=(0, 0, 14))
    # battery system
    add("BatteryTray", "CB09_BatteryTray", "BottomPlate", (0, 0, "-tray_H"), group="BatterySystem", expl=(0, 0, -32))
    add("Battery", "PH03_Battery_3S650", "BatteryTray", (0, 0, "tray_floor_t+batt_clear_z"), group="BatterySystem", kind="purchased", expl=(0, 0, -62))
    add("XT30_Lead", "PH05_XT30_Lead", "Battery", ("-(battery_L/2)", 0, "battery_H"), rotz=0, group="BatterySystem", kind="purchased", expl=(-24, 0, -62))
    # tray screws (from bottom-plate top face) + nuts in tray posts
    for i, (sx, sy) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
        px, py = sg(sx) + "tray_post_x", sg(sy) + "tray_post_y"
        add("Screw_M3x6_tray_%d" % i, "HW_M3x6", "BottomPlate", (px, py, "plate_t"), group="Hardware", kind="hardware", expl=(sx * 6, sy * 6, 12))
        add("Nut_M3_tray_%d" % i, "HW_M3_Nut", "BatteryTray", (px, py, "tray_H-m3_nut_t"), group="Hardware", kind="hardware", expl=(sx * 6, sy * 6, -32 - 8))
    # plate spacer boss bolts
    for i, (sx, sy) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
        px, py = sg(sx) + "boss_x", sg(sy) + "boss_y"
        add("Screw_M3x14_boss_%d" % i, "HW_M3x14", "TopPlate", (px, py, "plate_t"), group="Hardware", kind="hardware", expl=(0, 0, 80))
        add("Nut_M3_boss_%d" % i, "HW_M3_Nut", "BottomPlate", (px, py, "pocket_depth_proud-m3_nut_t"), group="Hardware", kind="hardware", expl=(0, 0, -16))
    # hatch screws
    for i, s in enumerate((1, -1)):
        add("Screw_M3x8_hatch_%d" % i, "HW_M3x8", "Hatch", (sg(s) + "hatch_lug_x", 0, "lug_t"), group="Hardware", kind="hardware", expl=(s * 4, 0, 112))
        add("Nut_M3_hatch_%d" % i, "HW_M3_Nut", "TopPlate", (sg(s) + "hatch_lug_x", 0, "pocket_depth_proud-m3_nut_t"), group="Hardware", kind="hardware", expl=(s * 4, 0, 18))
    # FC screws + nuts
    for i, (sx, sy) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
        px, py = sg(sx) + "fc_post_xy", sg(sy) + "fc_post_xy"
        add("Screw_M2x6_fc_%d" % i, "HW_M2x6", "PH04_AIO_FC_26x26" and "AIO_FC", (px, py, "fc_t"), group="Hardware", kind="hardware", expl=(sx * 3, sy * 3, 84))
        add("Nut_M2_fc_%d" % i, "HW_M2_Nut", "TopPlate", (px, py, "plate_t+fc_post_h-m2_nut_t"), group="Hardware", kind="hardware", expl=(sx * 3, sy * 3, 40))
    # arm modules + struts + clamp plates
    for q, sx, sy, ang in QUAD:
        cx = sg(sx) + "clamp_rc*" + K
        cy = sg(sy) + "clamp_rc*" + K
        ex, ey = sx * 0.7071, sy * 0.7071
        g = "ArmModule_" + q
        add("Arm_" + q, "CB04_Arm", "BottomPlate", (0, 0, "plate_t"), rotz=ang, group=g, expl=(ex * 62, ey * 62, 0))
        add("Cassette_" + q, "CB05_MotorCassette", "Arm_" + q, ("motor_r", 0, "arm_t"), group=g, expl=(ex * 62, ey * 62, 22))
        add("Motor_" + q, "PH01_Motor_XING2_1404", "Cassette_" + q, (0, 0, "cass_t+boss_h"), group=g, kind="purchased", expl=(ex * 62, ey * 62, 44))
        add("Prop_" + q, "PH02_Prop_Hurricane3016", "Motor_" + q, (0, 0, "motor_h+prop_seat"), group=g, kind="purchased", expl=(ex * 62, ey * 62, 78))
        add("ClampPlate_" + q, "CB06_ArmClampPlate", "TopPlate", (cx, cy, "plate_t"), rotz=ang, group=g, expl=(ex * 20, ey * 20, 56))
        add("Strut_" + q, "CB07_LandingStrut", "BottomPlate", (cx, cy, "-strut_H"), rotz=ang, group="LandingGear", expl=(ex * 28, ey * 28, -26))
        for j, s in enumerate((-1, 1)):
            hx = "%s(clamp_r2-clamp_r1)/2" % ("-" if s < 0 else "")
            add("Screw_M3x20_clamp_%s_%d" % (q, j), "HW_M3x20", "ClampPlate_" + q, (hx, 0, "clamp_plate_t"), group="Hardware", kind="hardware", expl=(ex * 20, ey * 20, 104))
            add("Nut_M3_clamp_%s_%d" % (q, j), "HW_M3_Nut", "Strut_" + q, (hx, 0, "strut_H-flange_t-0.4"), group="Hardware", kind="hardware", expl=(ex * 28, ey * 28, -26 - 14))
        for j, s in enumerate((-1, 1)):
            hx = "motor_r%s cass_bolt_sp/2" % ("-" if s < 0 else "+")
            hx = "motor_r%scass_bolt_sp/2" % ("-" if s < 0 else "+")
            add("Screw_M3x10_cass_%s_%d" % (q, j), "HW_M3x10", "Cassette_" + q, ("%scass_bolt_sp/2" % ("-" if s < 0 else ""), 0, "cass_t"), group="Hardware", kind="hardware", expl=(ex * 62, ey * 62, 34))
            add("Nut_M3_cass_%s_%d" % (q, j), "HW_M3_Nut", "Arm_" + q, (hx, 0, 0), group="Hardware", kind="hardware", expl=(ex * 62, ey * 62, -14))
        for j, (mx, my) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
            add("Screw_M2x6_motor_%s_%d" % (q, j), "HW_M2x6", "Cassette_" + q, (sg(mx) + "motor_pattern/2", sg(my) + "motor_pattern/2", "m2_cb_depth"), flip=True, group="Hardware", kind="hardware", expl=(ex * 62, ey * 62, 22 - 14))
    # skids + foot screws
    for i, s in enumerate((1, -1)):
        add("Skid_%s" % ("L" if s > 0 else "R"), "CB08_Skid", "BottomPlate", (0, sg(s) + "skid_y", "z_ground+plate_t"), group="LandingGear", expl=(0, s * 34, -62))
    for q, sx, sy, ang in QUAD:
        skid = "Skid_L" if sy > 0 else "Skid_R"
        add("Screw_M3x6_foot_%s" % q, "HW_M3x6", skid, (sg(sx) + "skid_foot_x", 0, "m3_head_k+0.4"), flip=True, group="Hardware", kind="hardware", expl=(0, sy * 34, -62 - 14))
        add("Nut_M3_foot_%s" % q, "HW_M3_Nut", "Strut_" + q, ("strut_run", 0, 0), group="Hardware", kind="hardware", expl=(sx * 28, sy * 28, -26 - 10))
    return I
