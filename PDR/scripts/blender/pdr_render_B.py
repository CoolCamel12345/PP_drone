"""Usage: Blender -b --python pdr_render_B.py -- [lowres] [only=name,name] [noblend]
Rebuilds Concept B with the existing builder, renders PDR views to PDR/renders/B, writes callout/dim meta JSON."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdr_common import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
LOW = "lowres" in argv
ONLY = None
for a in argv:
    if a.startswith("only="):
        ONLY = a[5:].split(",")
OUT = RB if not LOW else os.path.join(RB, "_lowres")
os.makedirs(OUT, exist_ok=True)

c, meta, ex, sc_col, floor = build_B()
sc = bpy.context.scene
fm_ = bpy.data.materials["floor"].node_tree.nodes["Principled BSDF"]; fm_.inputs["Roughness"].default_value = 0.78; fm_.inputs["Base Color"].default_value = (0.005, 0.0055, 0.006, 1)
mn, mx = extents(c); ctr = (mn + mx) / 2; span = mx - mn
emn, emx = ex_extents(c); ectr = (emn + emx) / 2; espan = emx - emn
D = max(span)
ED = max(espan)
W, H = (1280, 720) if LOW else (1920, 1080)
L.setup_render((W, H), samples=24 if LOW else 128)
TITLE = "CONCEPT B - MODULAR INDUSTRIAL"

def cam_look(name, loc, tgt, **kw):
    return L.add_camera(sc_col, name, loc, tgt, **kw)

R = 38.25
dd = concept_B.D
views = {}
# name: (camera, exposure, label, exploded?, light center, light D)
views["hero"] = (cam_look("cam_hero", (ctr.x + D * 2.05, ctr.y - D * 2.15, ctr.z + D * 1.4), ctr + Vector((0, 0, -span.z * 0.05)), lens=62), 0.0, "THREE-QUARTER", False, ctr, D)
views["front"] = (cam_look("cam_front", (ctr.x + D * 6, ctr.y, ctr.z), ctr, ortho=240), 1.3, "FRONT VIEW (ALONG NOSE AXIS)", False, ctr, D)
views["top"] = (cam_look("cam_top", (ctr.x, ctr.y, ctr.z + D * 6), ctr, ortho=520), 0.7, "TOP VIEW", False, ctr, D)
views["side"] = (cam_look("cam_side", (ctr.x, ctr.y - D * 6, ctr.z), ctr, ortho=400), 1.3, "SIDE VIEW", False, ctr, D)
views["exploded"] = (cam_look("cam_expl", (ectr.x + ED * 2.5, ectr.y - ED * 2.85, ectr.z + ED * 1.0), ectr, lens=62), 0.3, "EXPLODED ASSEMBLY", True, ectr, ED)

def closeup(name, tgt, direction, dist, lens, fstop, expo, label):
    tgt = Vector(tgt); loc = tgt + Vector(direction).normalized() * dist
    views[name] = (cam_look("cam_" + name, loc, tgt, lens=lens, dof_dist=dist, fstop=fstop), expo, label, False, tgt, 150)
s45 = dd * 0.64
closeup("detail_arm_clamp", (33, -33, 5.0), (-0.7, -0.7, 0.3), 160, 100, 11, 0.3, "DETAIL - ARM CLAMP BETWEEN PLATES")
closeup("detail_motor_cassette", (dd, -dd, 17.0), (0.45, -1.0, 0.55), 150, 70, 14, 0.8, "DETAIL - MOTOR CASSETTE AND PROPELLER")
closeup("detail_hatch_fc", (0, 0, 14.0), (0.6, -0.75, 0.55), 125, 70, 11, 0.0, "DETAIL - SERVICE HATCH / FC STACK REGION")
closeup("detail_battery_skid", (2, -24, -16.0), (0.35, -1.0, -0.08), 175, 70, 11, 1.8, "DETAIL - BATTERY TRAY, STRAP AND SKID MOUNT")

# ---------------- callouts (hero + exploded)
CALL = [("plate_top", "Top plate"), ("plate_bottom", "Bottom plate"), ("arm_FR", "Arm (replaceable)"),
        ("motor_cassette_FR", "Motor cassette"), ("motor_FR", "Motor (placeholder)"), ("prop_FR", "Propeller (placeholder)"),
        ("FC_ESC_stack_PLACEHOLDER", "FC/ESC stack (placeholder)"), ("service_hatch", "Service hatch"),
        ("battery_tray", "Battery tray"), ("battery_PLACEHOLDER_64x28x20", "Battery (placeholder)"),
        ("battery_strap", "Battery strap"), ("skid_R", "Skid"), ("skid_strut_RF", "Skid strut"),
        ("standoff_1", "M3 standoff"), ("clamp_screw_FR_27", "Arm-clamp screw")]
HERO_KEYS = ["plate_top", "plate_bottom", "arm_FR", "motor_cassette_FR", "motor_FR", "prop_FR", "service_hatch", "battery_tray", "skid_R", "skid_strut_RF", "clamp_screw_FR_27"]

def anchor_for(key, exploded):
    nm = f"B_{key}" + ("_x" if exploded else "")
    ob = bpy.data.objects[nm]
    ctr_ = bbox_center(ob)
    if key == "prop_FR":
        ctr_ = ob.location + Vector((0, 0, 2.0))
    if not exploded and key in HERO_ANCH:
        ctr_ = Vector(HERO_ANCH[key])
    return ctr_

ARMZ = 7.0
HERO_ANCH = dict(arm_FR=(31.8, 31.8, 4.0), clamp_screw_FR_27=(19.1, 19.1, 10.0), plate_top=(-10, -22.5, 8.5), plate_bottom=(-10, -24, -0.5), battery_tray=(10, -17.5, -14))
def write_callouts(view, exploded):
    cam = views[view][0]
    keys = [k for k, _ in CALL] if exploded else HERO_KEYS
    labels = dict(CALL)
    out = []
    for k in keys:
        p = anchor_for(k, exploded)
        out.append(dict(part=f"B_{k}", label=labels[k], x=proj(sc, cam, p)[0], y=proj(sc, cam, p)[1], world_mm=[round(v, 2) for v in p]))
    json.dump(dict(view=view, resolution=[W, H], callouts=out), open(os.path.join(OUT, f"callouts_{view}.json"), "w"), indent=1)

# ---------------- dimension meta (ortho top/side)
def dim_meta():
    out = {}
    allv = [v for p in c.parts for v in L.world_verts(p["obj"])]
    zmin = min(v.z for v in allv); zmax = max(v.z for v in allv)
    xmin = min(v.x for v in allv); xmax = max(v.x for v in allv)
    ymin = min(v.y for v in allv); ymax = max(v.y for v in allv)
    plo, phi = L.bbox(bpy.data.objects["B_plate_bottom"]); tlo, thi = L.bbox(bpy.data.objects["B_plate_top"])
    pr = bpy.data.objects["B_prop_FL"]
    ploc = pr.location
    Rmax = max(math.hypot(v.x - ploc.x, v.y - ploc.y) for v in L.world_verts(pr))
    sx_half = concept_B.D + Rmax
    mFL = bpy.data.objects["B_motor_FL"].location; mRR = bpy.data.objects["B_motor_RR"].location
    out["geometry_mm"] = dict(
        motor_diagonal=round(math.hypot(mFL.x - mRR.x, mFL.y - mRR.y), 2),
        prop_disc_diameter=round(2 * Rmax, 2),
        plate_thickness_bottom=round(phi[2] - plo[2], 2), plate_thickness_top=round(thi[2] - tlo[2], 2),
        plate_spacing=round(tlo[2] - phi[2], 2),
        span_x=round(2 * sx_half, 2), span_y=round(2 * sx_half, 2), height=round(zmax - zmin, 2),
        z_bottom_plate=[round(plo[2], 2), round(phi[2], 2)], z_top_plate=[round(tlo[2], 2), round(thi[2], 2)],
        zmin=round(zmin, 2), zmax=round(zmax, 2), 
        motor_FL_xy=[round(mFL.x, 2), round(mFL.y, 2)], motor_RR_xy=[round(mRR.x, 2), round(mRR.y, 2)],
        prop_FL_center_xy=[round(ploc.x, 2), round(ploc.y, 2)], prop_R_swept=round(Rmax, 2))
    out["note"] = "Prop swept-disc diameter = 2 x max blade-tip radius about hub axis (placeholder prop mesh); span = 2 x (motor offset + tip radius), independent of blade pose"
    for vname in ("top", "side", "front"):
        cam = views[vname][0]
        g = out["geometry_mm"]
        # sample projection to get px/mm and origin
        o = proj(sc, cam, (0, 0, 0)); e1 = proj(sc, cam, (100, 0, 0)); e2 = proj(sc, cam, (0, 100, 0)); e3 = proj(sc, cam, (0, 0, 100))
        out[vname] = dict(origin_px=o, px_per_100mm_x=[e1[0] - o[0], e1[1] - o[1]], px_per_100mm_y=[e2[0] - o[0], e2[1] - o[1]], px_per_100mm_z=[e3[0] - o[0], e3[1] - o[1]], resolution=[W, H], ortho_scale=cam.data.ortho_scale)
    json.dump(out, open(os.path.join(OUT, "dim_meta.json"), "w"), indent=1)

def render_view(name, hidden_ex=True):
    cam, expo, label, exploded, lc, lD = views[name]
    sc.view_settings.exposure = expo
    L.show(ex, c.col) if exploded else L.show(c.col, ex)
    floor.location.z = (emn.z - 4) if exploded else (mn.z - 0.2)
    set_lights = __import__("pdr_common").set_lights
    set_lights(sc_col, lc, lD)
    L.set_stamp(f"PP DRONE  |  {TITLE}  |  {label}  |  PRELIMINARY - CONCEPT GEOMETRY")
    L.render_to(os.path.join(OUT, f"{name}.png"), cam)

def want(n):
    return ONLY is None or n in ONLY

for n in views:
    if want(n):
        render_view(n)
if want("hero"): write_callouts("hero", False)
if want("exploded"): write_callouts("exploded", True)
if want("top") or want("side"): dim_meta()

# ---------------- component-id (recolour, hero angle)
if want("component_id"):
    def cmat(name, rgb, rough=0.45, metal=0.0, emit=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if emit:
            b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
        return m
    CAT = dict(
        printed=cmat("id_printed", (0.16, 0.17, 0.19), 0.5),
        motor=cmat("id_motor", (0.95, 0.42, 0.02), 0.4, 0.3, 0.12),
        prop=cmat("id_prop", (0.0, 0.55, 0.75), 0.4, 0.0, 0.12),
        fc=cmat("id_fc", (0.05, 0.62, 0.2), 0.4, 0.0, 0.15),
        battery=cmat("id_batt", (0.70, 0.10, 0.18), 0.4, 0.0, 0.15),
        fastener=cmat("id_fast", (0.92, 0.92, 0.90), 0.35, 0.6),
        other=cmat("id_other", (0.12, 0.13, 0.14), 0.6))
    cats = {}
    for p in c.parts:
        n = p["obj"].name
        if p["kind"] == "marking": cat = "printed"
        elif "_motor_" in n and "cassette" not in n: cat = "motor"
        elif "_prop_" in n: cat = "prop"
        elif "FC_ESC" in n: cat = "fc"
        elif "battery_PLACEHOLDER" in n: cat = "battery"
        elif p["kind"] == "fastener" or "standoff" in n: cat = "fastener"
        elif "strap" in n: cat = "other"
        else: cat = "printed"
        me = p["obj"].data
        if len(me.materials) == 0: me.materials.append(CAT[cat])
        else: me.materials[0] = CAT[cat]
        cats[n] = cat
    json.dump(cats, open(os.path.join(OUT, "component_categories.json"), "w"), indent=1)
    cam = cam_look("cam_cid", (ctr.x + D * 2.2, ctr.y - D * 2.3, ctr.z + D * 0.75), ctr + Vector((0, 0, -span.z * 0.02)), lens=62); lc, lD = ctr, D; cam.data.shift_x = -0.13
    sc.view_settings.exposure = 0.0
    L.show(c.col, ex); floor.location.z = mn.z - 0.2
    set_lights(sc_col, lc, lD)
    L.set_stamp(f"PP DRONE  |  {TITLE}  |  COMPONENT IDENTIFICATION  |  PRELIMINARY - CONCEPT GEOMETRY")
    L.render_to(os.path.join(OUT, "component_id_base.png"), cam)

if not LOW and "noblend" not in argv and ONLY is None:
    L.show(c.col, ex); ex.hide_viewport = True; floor.location.z = mn.z - 0.2
    os.makedirs(os.path.join(PDR, "blender"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PDR, "blender", "PDR_Concept_B_scene.blend"))
print("PDR RENDER DONE")
