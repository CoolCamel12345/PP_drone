"""Geometry + numeric interface checks for the PDR integration overlays.
Source of record: PDR/supporting/mechanical/freecad_B_dump.json (read-only dump of the FreeCAD Concept B master).
Published component numbers: PDR/supporting/research/component_data.json. SI units (mm unless stated).
Run directly to write PDR/supporting/mechanical/integration_numbers.json."""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DUMP = os.path.join(ROOT, "PDR", "supporting", "mechanical", "freecad_B_dump.json")
D = json.load(open(DUMP))
P = {r["A"]: r["B"] for r in D["params"][1:] if "A" in r}
LINKS = {l["name"]: l for l in D["links"]}

# published component numbers (component_data.json; manufacturer/retailer claims)
PUB = dict(motor_d=19.9, motor_h=18.4, motor_pat=9.0, motor_hole_d=2.0, shaft_d=1.5, shaft_prot=4.0,
           prop_d=76.49, hub_t=5.5, bore=1.5, aio_pat=26.0, bat=(64.0, 28.0, 20.0), strap_w=10.0, strap_L=180.0)

def feat(body, name):
    for f in D["features"][body]:
        if f["name"] == name:
            return f
    raise KeyError(name)

def sk_polygon(body, name):
    lines = [g for g in feat(body, name)["geo"] if g["t"] == "line"]
    # chain lines into a loop
    segs = [(tuple(g["p1"]), tuple(g["p2"])) for g in lines]
    return segs

def loops(segs, tol=1e-6):
    segs = list(segs); out = []
    while segs:
        a, b = segs.pop(0); pts = [a, b]
        changed = True
        while changed:
            changed = False
            for i, (p, q) in enumerate(segs):
                if math.dist(p, pts[-1]) < tol: pts.append(q); segs.pop(i); changed = True; break
                if math.dist(q, pts[-1]) < tol: pts.append(p); segs.pop(i); changed = True; break
        out.append(pts)
    return [Polygon(p) for p in out if len(p) >= 4]

def circles(body, name):
    return [(tuple(g["c"]), g["r"]) for g in feat(body, name)["geo"] if g["t"] == "circle"]

def place(geom, link):
    l = LINKS[link]
    g = rotate(geom, l["rot_deg"][0], origin=(0, 0))
    return translate(g, l["pos"][0], l["pos"][1])

def pt_place(xy, link):
    l = LINKS[link]; a = math.radians(l["rot_deg"][0]); x, y = xy
    return (l["pos"][0] + x * math.cos(a) - y * math.sin(a), l["pos"][1] + x * math.sin(a) + y * math.cos(a))

def outline(body, sk):
    pl = loops(sk_polygon(body, sk))
    return max(pl, key=lambda p: p.area)

def compute():
    N = {}
    top = outline("TopPlate", "Sk_plan001"); bot = outline("BottomPlate", "Sk_plan")
    hatch_out = outline("Hatch", "Sk_outer"); hatch_cav = outline("Hatch", "Sk_cavity")
    ears = loops(sk_polygon("Hatch", "Sk_ears"))
    arm = outline("Arm", "Sk_plan002")
    # --- A. assembly placement self-check (advisor: toEuler = yaw,pitch,roll => rot about Z)
    fl_motor = pt_place((P["motor_u"], 0), "L_Arm_FL")
    N["placement_check"] = dict(arm_FL_local_motor_u_world=[round(fl_motor[0], 3), round(fl_motor[1], 3)],
                                motor_FL_link=LINKS["L_PLACEHOLDER_Motor_FL"]["pos"][:2],
                                residual_mm=round(math.dist(fl_motor, LINKS["L_PLACEHOLDER_Motor_FL"]["pos"][:2]), 4))
    cb = P["cass_bolt_sp"] / 2
    N["cassette_bolts_on_arm_holes_mm"] = [round(P["motor_u"] - cb, 3), round(P["motor_u"] + cb, 3),
                                           [c[0][0] for c in circles("Arm", "Sk_plan002")]]
    # --- B. FC posts vs 26x26
    posts = circles("TopPlate", "Sk_fcposts"); holes = circles("TopPlate", "Sk_fcholes")
    N["fc_posts_xy_mm"] = sorted([list(c[0]) for c in posts])
    N["fc_post_pitch_x_mm"] = 2 * max(c[0][0] for c in posts); N["fc_post_pitch_y_mm"] = 2 * max(c[0][1] for c in posts)
    N["fc_pitch_published_mm"] = PUB["aio_pat"]
    N["fc_pitch_delta_mm"] = N["fc_post_pitch_x_mm"] - PUB["aio_pat"]
    N["fc_post_d_mm"] = 2 * posts[0][1]; N["fc_hole_d_mm_printed_assumed"] = 2 * holes[0][1]
    # --- C. cassette
    mh = circles("Cassette", "Sk_m2"); boss = circles("Cassette", "Sk_boss")[0]; bore = circles("Cassette", "Sk_bore")[0]
    N["cass_m2_pitch_x_mm"] = 2 * max(abs(c[0][0]) for c in mh); N["cass_m2_pitch_published_mm"] = PUB["motor_pat"]
    N["cass_m2_delta_mm"] = N["cass_m2_pitch_x_mm"] - PUB["motor_pat"]
    N["cass_m2_hole_d_mm_printed_assumed"] = 2 * mh[0][1]; N["motor_hole_d_published_mm"] = PUB["motor_hole_d"]
    rc = math.hypot(4.5, 4.5); N["cass_m2_hole_centre_radius_mm"] = round(rc, 3)
    N["boss_r_mm"] = boss[1]; N["m2_hole_outer_reach_mm"] = round(rc + mh[0][1], 3)
    N["m2_hole_boss_breakout_mm"] = round(rc + mh[0][1] - boss[1], 3)
    N["m2_hole_to_bore_wall_mm"] = round(rc - mh[0][1] - bore[1], 3)
    N["cass_stack_at_holes_mm"] = P["cass_t"] + P["boss_h"]
    N["motor_body_d_mm"] = PUB["motor_d"]; N["boss_d_mm"] = 2 * boss[1]
    N["prop_plane_above_motor_top_mm"] = round(P["z_prop"] - (P["z_motor"] + P["motor_h"]), 3)
    N["shaft_tip_above_motor_top_mm"] = PUB["shaft_prot"]
    N["hub_t_mm"] = PUB["hub_t"]
    N["hub_top_minus_shaft_tip_mm_if_hub_at_prop_gap"] = round(PUB["hub_t"] + P["prop_gap"] - PUB["shaft_prot"], 3)
    N["shaft_engagement_in_hub_mm_if_hub_at_prop_gap"] = round(PUB["shaft_prot"] - P["prop_gap"], 3)
    N["shaft_engagement_in_hub_mm_if_hub_on_bell"] = PUB["shaft_prot"]
    # cassette M2 holes in the ARM frame vs arm outline / arm holes (cassette sits directly on the arm)
    m2_arm = [(P["motor_u"] + c[0][0], c[0][1]) for c in mh]
    N["m2_holes_arm_frame_uv_mm"] = [[round(u, 3), round(v, 3)] for u, v in m2_arm]
    N["m2_holes_all_over_solid_arm"] = all(arm.buffer(-0.01).contains(Point(u, v).buffer(1.1)) for u, v in m2_arm)
    arm_holes = [(c[0], c[1]) for c in circles("Arm", "Sk_plan002")]
    N["arm_hole_min_dist_to_m2_hole_centre_mm"] = round(min(math.dist(h[0], q) for h in arm_holes for q in m2_arm), 3)
    N["m3_head_gap_under_motor_mm"] = round(P["z_motor"] - (P["z_cass"] + P["cass_t"]), 3)
    N["cass_m3_hole_centre_from_motor_axis_mm"] = P["cass_bolt_sp"] / 2
    N["bore_d_mm"] = P["bore_d"]; N["bore_floor"] = "arm A1 top face (cassette bore is through; arm directly beneath)"
    # --- D. battery / rails
    rails = loops(sk_polygon("BottomPlate", "Sk_rails"))
    ry = sorted({round(abs(y), 3) for r in rails for _, y in r.exterior.coords})
    rail_inner = min(ry); N["rail_inner_gap_mm"] = 2 * rail_inner
    N["battery_W_mm"] = PUB["bat"][1]; N["rail_side_clearance_mm"] = rail_inner - PUB["bat"][1] / 2
    N["batt_clear_param_mm_per_side"] = P["batt_clear"]; N["batt_clear_implied_rail_gap_mm"] = PUB["bat"][1] + 2 * P["batt_clear"]
    N["battery_L_mm"] = PUB["bat"][0]; N["plate_L_mm"] = P["plate_L"]; N["battery_overhang_each_end_mm"] = (PUB["bat"][0] - P["plate_L"]) / 2
    N["rail_L_mm"] = P["rail_L"]
    N["bay_clear_above_battery_mm"] = round((P["z_tplate"] - (P["z_bplate"] + P["plate_t"])) - PUB["bat"][2], 3)
    N["bay_gap_mm"] = P["bay_gap"]
    sl = loops(sk_polygon("BottomPlate", "Sk_plan"))
    slots = [r for r in sl if r.area < 100]
    N["strap_slot_mm"] = [round(slots[0].bounds[2] - slots[0].bounds[0], 3), round(slots[0].bounds[3] - slots[0].bounds[1], 3)]
    N["strap_slot_x_mm"] = sorted({round(abs(s.centroid.x), 3) for s in slots})
    N["strap_width_published_mm"] = PUB["strap_w"]; N["strap_slot_margin_to_width_each_side_mm"] = (N["strap_slot_mm"][1] - PUB["strap_w"]) / 2
    # arm vs rails plan overlap (z ranges overlap: arm -10.5..-4.5 , rails -10.5..-6.5)
    arm_fl = place(arm, "L_Arm_FL"); rail_u = unary_union(rails)
    N["arm_to_rail_min_plan_gap_mm_FL"] = round(arm_fl.distance(rail_u), 3)
    arm_posts = [pt_place((x, 0), "L_Arm_FL") for x in (-4, 4)]
    N["arm_post_to_rail_gap_mm"] = round(min(Point(p).buffer(3.5).distance(rail_u) for p in arm_posts), 3)
    N["arm_post_to_battery_gap_mm"] = round(min(Point(p).buffer(3.5).distance(box(-32, -14, 32, 14)) for p in arm_posts), 3)
    # --- E. skid
    sk = circles("Skid", "Sk_bolts"); bh = [c[0] for c in circles("BottomPlate", "Sk_plan") if abs(abs(c[0][1]) - 27) < 1e-6]
    N["skid_bolt_x_mm"] = sorted(c[0][0] for c in sk); N["plate_skid_holes_xy_mm"] = sorted(bh)
    N["skid_y_offset_mm"] = P["skid_y"]
    # --- F. hatch
    N["hatch_lug_holes_top_plate_y_mm"] = sorted(c[0][1] for c in circles("TopPlate", "Sk_plan001") if abs(c[0][0]) < 1e-6)
    N["hatch_lug_holes_hatch_y_mm"] = sorted(c[0][1] for c in circles("Hatch", "Sk_earholes"))
    fc = box(-16, -16, 16, 16)
    ov = fc.difference(hatch_cav)
    N["fc_placeholder_outside_hatch_cavity_plan_area_mm2"] = round(ov.area, 4)
    N["fc_placeholder_overlap_volume_mm3"] = round(ov.area * P["fc_stack_h"], 3)
    N["hatch_cavity_corner_x_plus_y_mm"] = round(hatch_cav.exterior.coords[1][0] + hatch_cav.exterior.coords[1][1], 3)
    cav_top = P["z_tplate"] + P["plate_t"] + 11.0
    N["hatch_cavity_ceiling_z_mm"] = cav_top
    N["fc_placeholder_top_z_mm"] = P["z_fc"] + P["fc_stack_h"]
    N["fc_to_cavity_ceiling_clearance_mm"] = round(cav_top - (P["z_fc"] + P["fc_stack_h"]), 3)
    N["fc_post_top_z_mm"] = P["z_tplate"] + P["plate_t"] + P["fc_post_h"]; N["fc_underside_z_mm"] = P["z_fc"]
    pc = (P["motor_xy"], P["motor_xy"]); pr = PUB["prop_d"] / 2
    N["hatch_to_prop_plan_clearance_mm"] = round(Point(pc).distance(hatch_out) - pr, 3)
    N["hatch_z_range_mm"] = [13.5, 13.5 + P["hatch_h"]]; N["prop_plane_z_mm"] = P["z_prop"]
    N["prop_plane_inside_hatch_z_range"] = bool(13.5 <= P["z_prop"] <= 13.5 + P["hatch_h"])
    N["prop_to_prop_adjacent_gap_mm"] = round(2 * P["motor_xy"] - PUB["prop_d"], 3)
    N["prop_r_mm"] = pr
    return N, dict(top=top, bot=bot, hatch_out=hatch_out, hatch_cav=hatch_cav, ears=ears, arm=arm, rails=rails)

if __name__ == "__main__":
    N, _ = compute()
    out = os.path.join(ROOT, "PDR", "supporting", "mechanical", "integration_numbers.json")
    json.dump(N, open(out, "w"), indent=1)
    for k, v in N.items(): print(k, v)
