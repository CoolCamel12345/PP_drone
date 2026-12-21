"""Blender: integration scene (printed FreeCAD-master STLs + envelope models of purchased components) and renders.
Usage: Blender -b --python build_integration.py -- [lowres] [view1,view2,...]
Printed geometry: Mechanical/stl/concept_B/{BottomPlate,TopPlate,Hatch,Arm,MotorCassette,Skid}.stl (unprefixed = FreeCAD frame, read-only)
placed with the link placements in PDR/supporting/mechanical/freecad_B_dump.json (yaw about Z; see integ_geom placement check).
Purchased components are ENVELOPES from published dimensions (component_data.json); unpublished features are labelled placeholders.
Outputs: PDR/renders/integration/_base/<view>.png (+ <view>.json anchors), PDR/blender/PDR_Integration_scene.blend."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "PDR", "scripts", "blender"))
from pdr_common import *          # L (ppd_lib), bpy, Vector, set_lights, proj, PDR
import bmesh
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
LOW = "lowres" in ARGS
ONLY = [a for a in ARGS if a != "lowres"]
ONLY = ONLY[0].split(",") if ONLY else None
STL = os.path.join(ROOT, "Mechanical", "stl", "concept_B")
D = json.load(open(os.path.join(PDR, "supporting", "mechanical", "freecad_B_dump.json")))
LINKS = {l["name"]: l for l in D["links"]}
PR = {r["A"]: r["B"] for r in D["params"][1:] if "A" in r}
OUTD = os.path.join(PDR, "renders", "integration", "_base"); os.makedirs(OUTD, exist_ok=True)

c = L.reset_scene("INT")
CORN = {"FL": (1, 1), "FR": (1, -1), "RR": (-1, -1), "RL": (-1, 1)}
# ------------------------------------------------------------------ materials
def solid(name, rgb, metal=0.0, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def ghost(name, rgb, base=0.10, rough=0.35, emit=0.0):
    """Translucent shader: transparent body with Fresnel rim so edges stay readable."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); pb = nt.nodes.new("ShaderNodeBsdfPrincipled")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs["From Min"].default_value = 0.0; mp.inputs["From Max"].default_value = 1.0
    mp.inputs["To Min"].default_value = base; mp.inputs["To Max"].default_value = 0.95
    pb.inputs["Base Color"].default_value = (*rgb, 1); pb.inputs["Roughness"].default_value = rough
    if emit:
        pb.inputs["Emission Color"].default_value = (*rgb, 1); pb.inputs["Emission Strength"].default_value = emit
    nt.links.new(lw.outputs["Fresnel"], mp.inputs["Value"]); nt.links.new(mp.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(pb.outputs["BSDF"], mix.inputs[2]); nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m
GREY = (0.20, 0.21, 0.23); CYAN = (0.02, 0.52, 0.64); AMBER = (0.85, 0.42, 0.03); GREEN = (0.03, 0.50, 0.19)
M = dict(
    printed=solid("printed", GREY, 0, 0.5), printed_g=ghost("printed_g", (0.30, 0.31, 0.33), base=0.05),
    cyan=solid("cyan", CYAN, 0, 0.35, 0.6), cyan_g=ghost("cyan_g", CYAN, base=0.35, emit=0.8),
    amber=solid("amber", AMBER, 0.2, 0.35, 0.5), amber_g=ghost("amber_g", AMBER, base=0.03, emit=0.15),
    green=solid("green", GREEN, 0, 0.35, 0.4), green_g=ghost("green_g", GREEN, base=0.4, emit=0.5),
    amberedge=solid("amberedge", AMBER, 0, 0.4, 3.0), steel=solid("steel", (0.55, 0.57, 0.6), 1.0, 0.3))

# ------------------------------------------------------------------ objects
OBJ = {}; GROUP = {}; KIND = {}
def reg(ob, name, group, kind, mat_key):
    ob.name = name
    if ob.name not in c.col.objects:
        for cc in list(ob.users_collection): cc.objects.unlink(ob)
        c.col.objects.link(ob)
    if not ob.data.materials: ob.data.materials.append(M[mat_key])
    ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = M[mat_key]
    OBJ[name] = ob; GROUP[name] = group; KIND[name] = kind
    return ob
def load_stl(fn):
    bpy.ops.wm.stl_import(filepath=os.path.join(STL, fn)); ob = bpy.context.selected_objects[0]
    for p in ob.data.polygons: p.use_smooth = False
    return ob
def inst(base, name, group, link):
    l = LINKS[link]
    ob = bpy.data.objects.new(name, base.data); c.col.objects.link(ob)
    ob.location = l["pos"]; ob.rotation_euler = (0, 0, math.radians(l["rot_deg"][0]))
    return reg(ob, name, group, "printed", "printed")
bases = {n: load_stl(n + ".stl") for n in ("BottomPlate", "TopPlate", "Hatch", "Arm", "MotorCassette", "Skid")}
inst(bases["BottomPlate"], "BottomPlate", "bottom", "L_BottomPlate"); inst(bases["TopPlate"], "TopPlate", "top", "L_TopPlate")
inst(bases["Hatch"], "Hatch", "hatch", "L_Hatch"); inst(bases["Skid"], "Skid_L", "skid", "L_Skid_L"); inst(bases["Skid"], "Skid_R", "skid", "L_Skid_R")
for k in CORN:
    inst(bases["Arm"], f"Arm_{k}", "arm", f"L_Arm_{k}"); inst(bases["MotorCassette"], f"Cassette_{k}", "cass", f"L_MotorCassette_{k}")
for n, b in bases.items():
    for cc in list(b.users_collection): cc.objects.unlink(b)
def prim_cyl(name, r, h, seg=64):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); c.col.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    return ob
def prim_box(name, x, y, h, bev=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= x; v.co.y *= y; v.co.z = (v.co.z + 0.5) * h
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); c.col.objects.link(ob)
    if bev:
        md = ob.modifiers.new("bev", 'BEVEL'); md.width = bev; md.segments = 3
    return ob
MOT_D, MOT_H, SH_D, SH_P, PR_D, HUB_T = 19.9, 18.4, 1.5, 4.0, 76.49, 5.5      # published
HUB_D_ILLUSTRATIVE = 9.0                                                       # NOT published (illustrative)
for k, (sx, sy) in CORN.items():
    mx = LINKS[f"L_PLACEHOLDER_Motor_{k}"]["pos"]; yaw = math.radians(LINKS[f"L_PLACEHOLDER_Motor_{k}"]["rot_deg"][0])
    m = prim_cyl(f"Motor_{k}", MOT_D / 2, MOT_H); m.location = mx; m.rotation_euler[2] = yaw
    # mark the 9x9 hole pattern on the motor base as tiny discs is NOT done (hole positions on bell underside are unpublished except pitch)
    reg(m, f"Motor_{k}", "motor", "purchased", "amber")
    s = prim_cyl(f"Shaft_{k}", SH_D / 2, SH_P, 24); s.location = (mx[0], mx[1], mx[2] + MOT_H); reg(s, f"Shaft_{k}", "motor", "purchased", "steel")
    pz = LINKS[f"L_PROPDISC_{k}"]["pos"]
    p = prim_cyl(f"Prop_{k}", PR_D / 2, 1.0, 128); p.location = pz; reg(p, f"Prop_{k}", "prop", "purchased", "amber_g")
    h = prim_cyl(f"Hub_{k}", HUB_D_ILLUSTRATIVE / 2, HUB_T, 48); h.location = pz; reg(h, f"Hub_{k}", "prop", "purchased", "amber")
bat = prim_box("Battery", 64.0, 28.0, 20.0, bev=1.0); bat.location = LINKS["L_PLACEHOLDER_Battery"]["pos"]; reg(bat, "Battery", "bat", "purchased", "green")
fc = prim_box("FC", 32.0, 32.0, 8.0); fc.location = LINKS["L_PLACEHOLDER_FC_Stack"]["pos"]; reg(fc, "FC", "fc", "purchased", "cyan_g")
fce = prim_box("FCedge", 32.0, 32.0, 8.0); fce.location = fc.location
wf = fce.modifiers.new("wf", 'WIREFRAME'); wf.thickness = 0.35; wf.use_even_offset = True; reg(fce, "FCedge", "fc", "purchased", "amberedge")
for i, (sx, sy) in enumerate([(1, 1), (1, -1), (-1, -1), (-1, 1)]):
    mk = prim_cyl(f"FCmark_{i}", 1.0, 0.4, 24); mk.location = (13 * sx, 13 * sy, 24.5); reg(mk, f"FCmark_{i}", "fc", "purchased", "cyan")
aio = prim_box("AIOboard", 32.0, 32.0, 1.0); aio.location = (0, 0, 40); reg(aio, "AIOboard", "env", "purchased", "amber_g")
aioe = prim_box("AIOboardEdge", 32.0, 32.0, 1.0); aioe.location = (0, 0, 40)
wf2 = aioe.modifiers.new("wf", 'WIREFRAME'); wf2.thickness = 0.3; wf2.use_even_offset = True; reg(aioe, "AIOboardEdge", "env", "purchased", "amberedge")
for i, (sx, sy) in enumerate([(1, 1), (1, -1), (-1, -1), (-1, 1)]):
    mk = prim_cyl(f"AIOmark_{i}", 1.1, 1.3, 24); mk.location = (13 * sx, 13 * sy, 40); reg(mk, f"AIOmark_{i}", "env", "purchased", "cyan")
BASE = {n: (ob.location.copy(), ob.rotation_euler.copy()) for n, ob in OBJ.items()}

# ------------------------------------------------------------------ layouts
def layout(kind):
    for n, ob in OBJ.items(): ob.location = BASE[n][0].copy()
    if kind != "exploded": return
    off = {}
    off["Skid_L"] = (0, 0, -20); off["Skid_R"] = (0, 0, -20); off["BottomPlate"] = (0, 0, 0)
    off["Battery"] = (0, 0, 20); off["TopPlate"] = (0, 0, 38); off["FC"] = (0, 0, 54); off["FCedge"] = (0, 0, 54)
    off["Hatch"] = (0, 0, 72)
    for i in range(4): off[f"FCmark_{i}"] = (0, 0, 54)
    for k, (sx, sy) in CORN.items():
        r = 40 / math.sqrt(2)
        off[f"Arm_{k}"] = (sx * r, sy * r, 12); off[f"Cassette_{k}"] = (sx * r, sy * r, 26)
        off[f"Motor_{k}"] = (sx * r, sy * r, 38); off[f"Shaft_{k}"] = (sx * r, sy * r, 38)
        off[f"Prop_{k}"] = (sx * r, sy * r, 52); off[f"Hub_{k}"] = (sx * r, sy * r, 52)
    for n, o in off.items(): OBJ[n].location = BASE[n][0] + Vector(o)
    bpy.context.view_layer.update()
def apply_vis(spec):
    """spec: dict group-or-name -> 'solid'|'ghost'|'hide' ; names override groups."""
    for n, ob in OBJ.items():
        mode = spec.get(n, spec.get(GROUP[n], "hide"))
        ob.hide_render = (mode == "hide"); ob.hide_viewport = ob.hide_render
        if mode in ("solid", "ghost"):
            mk = ob.material_slots[0].material.name
            base = mk[:-2] if mk.endswith("_g") else mk
            key = base + "_g" if (mode == "ghost" and (base + "_g") in M) else base
            if n.startswith("Prop_"): key = "amber_g"
            ob.material_slots[0].material = M[key]
def W(name, local):
    bpy.context.view_layer.update(); return OBJ[name].matrix_world @ Vector(local)

# ------------------------------------------------------------------ views
ASM = "assembled"
V = {}
def view(name, layout_kind, vis, cam, target, lens, anchors, lines=(), title="", sub="", moves=None, nofloor=False, res=None):
    V[name] = dict(res=res, nofloor=nofloor, moves=moves or {}, layout=layout_kind, vis=vis, cam=cam, target=target, lens=lens, anchors=anchors, lines=lines, title=title, sub=sub)
# 1) motor + prop on cassette on arm (FL), seated
view("01_motor_prop_cassette", ASM,
     {"arm": "hide", "Arm_FL": "solid", "Cassette_FL": "solid", "Motor_FL": "solid", "Shaft_FL": "solid", "Prop_FL": "solid", "Hub_FL": "solid", "BottomPlate": "ghost", "TopPlate": "ghost"},
     (-20, 16, 120), (44, 44, 10), 50,
     [(1, "Motor_FL", (0, 0, 12), "XING2 1404 motor (envelope dia 19.9 x 18.4)", "seated on cassette boss"),
      (2, "Hub_FL", (0, 0, 5.5), "Gemfan 3016 prop (swept disc dia 76.49; hub dia is illustrative)", "bore 1.5 on shaft; retention not published"),
      (3, "Cassette_FL", (0, -7, 5), "MotorCassette C1 (printed)", "dia 14 boss; M2 9 x 9 mm pattern under motor"),
      (4, "Arm_FL", (36, 0, 6), "Arm A1 (printed)", "C1 bolted by 2x M3 at 19 mm pitch"),
      ])
# 1b) lifted so the M2 pattern is visible
view("01b_motor_lift_m2_pattern", ASM,
     {"Arm_FL": "solid", "Cassette_FL": "solid", "Motor_FL": "solid", "Shaft_FL": "solid", "BottomPlate": "ghost"},
     (-25, 42, 100), (45.5, 45.5, 16), 50,
     [(1, "Motor_FL", (0, 0, 9), "XING2 1404 motor lifted 20 mm", "M2 on 9 x 9 mm (published); motor hole dia 2 mm"),
      (2, "Cassette_FL", (4.5, 4.5, 5), "C1 M2 holes at +/-4.5 mm (hole dia 2.2, assumed)", "pattern matches published 9 x 9"),
      (3, "Cassette_FL", (0, 0, 5), "C1 dia 14 boss, dia 7 relief bore", "M2 holes notch boss edge by 0.464 mm"),
      ], lines=[("Motor_FL", (sx * 4.5, sy * 4.5, 0), "Cassette_FL", (sx * 4.5, sy * 4.5, 5)) for sx in (1, -1) for sy in (1, -1)],
     moves={"Motor_FL": (0, 0, 20), "Shaft_FL": (0, 0, 20)})
# 2) FC stack on top-plate posts, hatch ghosted
view("02_fc_stack_hatch", ASM,
     {"TopPlate": "solid", "FC": "solid", "FCedge": "solid", "Hatch": "ghost", "bottom": "ghost", "FCmark_0": "solid", "FCmark_1": "solid", "FCmark_2": "solid", "FCmark_3": "solid"},
     (-38, 34, 125), (0, 0, 16), 50,
     [(1, "FC", (16, 0, 4), "AIO FC: PLACEHOLDER 32 x 32 x 8 envelope (outline, height unpublished)", "cyan marks = published 26 x 26 pattern"),
      (2, "TopPlate", (13, 13, 6), "TopPlate P2 FC posts: dia 5 x 3 mm at +/-13 mm", "M2 holes dia 2.2 (assumed); AIO hole dia unpublished"),
      (3, "Hatch", (14, 17.5, 11), "Hatch H1 (ghost): cavity ceiling z 24.5", "FC top = ceiling: 0.0 mm; corner overlap 1.1 mm3"),
      (4, "Hatch", (0, -27, 3), "Hatch lug (x2): M3 clearance holes at y +/-24", "thread / insert not designed"),
      ])
# 3) battery in bay, strap slots
view("03_battery_bay", ASM,
     {"bottom": "ghost", "top": "ghost", "Battery": "ghost"},
     (-30, 17, 125), (0, 0, 0), 50,
     [(1, "Battery", (32, 0, 10), "RDQ 3S 650 mAh pack envelope 64 x 28 x 20 (seller data)", "XT30 / balance lead exit: TBD"),
      (2, "BottomPlate", (0, 16, 7), "BottomPlate P1 rails 2 x 4 mm, 30 mm gap", "1.0 mm per side vs pack; batt_clear param says 3"),
      (3, "BottomPlate", (22, 0, 3), "Strap slots 3 x 16 mm at x +/-22", "strap 10 mm wide published; route TBD"),
      (4, "TopPlate", (22, 0, 3), "TopPlate P2 slot (same pattern)", "1.0 mm bay clearance above pack"),
      ])
# 4) full assembly
view("04_full_assembly", ASM,
     {"bottom": "ghost", "top": "ghost", "hatch": "ghost", "arm": "ghost", "cass": "ghost", "skid": "ghost",
      "motor": "solid", "prop": "solid", "bat": "solid", "fc": "solid", "FCedge": "solid", "FCmark_0": "solid", "FCmark_1": "solid", "FCmark_2": "solid", "FCmark_3": "solid"},
     (-30, 48, 390), (0, 0, 2), 50,
     [(1, "Motor_FL", (0, 0, 14), "4x XING2 1404 motor", "C1 M2 9 x 9 pattern (x4)"),
      (2, "Hub_FR", (0, 0, 5.5), "4x Gemfan 3016 prop (disc envelope)", "hatch plan clearance 3.757 mm"),
      (3, "FC", (16, 0, 4), "AIO FC (placeholder 32 mm)", "P2 posts, 26 x 26 mm"),
      (4, "Battery", (-32, 0, 10), "Battery 64 x 28 x 20", "P1 rails / strap slots"),
      (5, "Hatch", (0, -18, 8), "Hatch H1", "M3 lugs on P2"),
      ])
# 5) exploded
view("05_exploded_purchased_to_printed", "exploded",
     {"bottom": "solid", "top": "solid", "hatch": "solid", "arm": "solid", "cass": "solid", "skid": "solid",
      "motor": "solid", "prop": "solid", "bat": "solid", "fc": "solid", "FCedge": "solid", "FCmark_0": "solid", "FCmark_1": "solid", "FCmark_2": "solid", "FCmark_3": "solid"},
     (-8, 26, 450), (0, 0, 32), 50,
     [(1, "Motor_FL", (0, 0, 9), "Motor -> C1 MotorCassette", "4x M2, 9 x 9 mm"),
      (2, "Prop_FL", (0, 0, 5.5), "Prop -> motor shaft", "dia 1.5 bore; retention unpublished"),
      (3, "FC", (16, -16, 4), "AIO FC -> P2 TopPlate", "4x M2 posts, 26 x 26 mm"),
      (4, "Battery", (32, 0, 5), "Battery -> P1 BottomPlate", "rails + strap slots; XT30 exit TBD"),
      (5, "Cassette_FL", (0, 0, 3), "C1 -> A1 Arm", "2x M3, 19 mm"),
      (6, "Arm_FL", (0, 0, 20), "A1 -> P1/P2", "2x M3 clamp posts"),
      (7, "Hatch", (0, -26, 4), "H1 Hatch -> P2", "2x M3 lugs"),
      (8, "Skid_R", (0, 0, 14), "S1 Skid -> P1", "2x M3"),
      ],
     lines=[("Motor_FL", (0, 0, 0), "Cassette_FL", (0, 0, 5)), ("Prop_FL", (0, 0, 0), "Motor_FL", (0, 0, 22.4)),
            ("Cassette_FL", (0, 0, 0), "Arm_FL", (32.04, 0, 6)), ("Battery", (0, 0, 0), "BottomPlate", (0, 0, 3)),
            ("Hatch", (0, 24, 3), "TopPlate", (0, 24, 3)), ("Skid_R", (14, 0, 22), "BottomPlate", (14, -27, 0))] +
           [("FC", (sx * 13, sy * 13, 0), "TopPlate", (sx * 13, sy * 13, 6)) for sx in (1, -1) for sy in (1, -1)])
# 6) skid interface
view("06_skid_interface", ASM,
     {"BottomPlate": "solid", "Skid_L": "solid", "Skid_R": "solid"},
     (-60, -26, 190), (0, 0, -22), 50,
     [(1, "Skid_R", (14, 0, 22), "Skid S1 upright top: M3 hole at x = +14 (2 per skid)", "S1 lowered 22 mm for clarity"),
      (2, "BottomPlate", (14, -27, 0), "P1 underside hole dia 3.4 at (14, -27)", "matches skid bolt x = +/-14 (printed-to-printed)"),
      ], lines=[("Skid_R", (sx * 14, 0, 22), "BottomPlate", (sx * 14, -27, 0)) for sx in (1, -1)] + [("Skid_L", (sx * 14, 0, 22), "BottomPlate", (sx * 14, 27, 0)) for sx in (1, -1)],
     moves={"Skid_R": (0, 0, -22), "Skid_L": (0, 0, -22)}, nofloor=True)
# 7) hatch lug interface (section-like, close)
view("07_hatch_lug_interface", ASM,
     {"TopPlate": "solid", "Hatch": "solid"},
     (-90, 34, 130), (0, -20, 24), 50,
     [(1, "Hatch", (0, -24, 3), "Hatch lug (lifted 16 mm): M3 clearance dia 3.4 at y = -24", "to TopPlate P2 hole at (0, -24); dashed line = mating axis"),
      (2, "TopPlate", (0, -24, 3), "P2 hole dia 3.4 at y = -24 (matches lug hole)", "no insert/thread designed: retention fastener TBD"),
      ], lines=[("Hatch", (0, -24, 0), "TopPlate", (0, -24, 3))] , moves={"Hatch": (0, 0, 16)})

# envelope-only views (component images, square)
AM_ = {"AIOboard": "solid", "AIOboardEdge": "solid", "AIOmark_0": "solid", "AIOmark_1": "solid", "AIOmark_2": "solid", "AIOmark_3": "solid"}
view("env_motor", ASM, {"Motor_FL": "solid", "Shaft_FL": "solid"}, (-35, 22, 42), (46.7, 46.7, 12), 50, [], res=(1000, 1000))
view("env_prop", ASM, {"Prop_FL": "solid", "Hub_FL": "solid"}, (-35, 30, 95), (46.7, 46.7, 22), 50, [], res=(1000, 1000))
view("env_aio", ASM, AM_, (-30, 38, 50), (0, 0, 40), 50, [], res=(1000, 1000))
view("env_battery", ASM, {"Battery": "solid"}, (-32, 26, 90), (0, 0, 0), 50, [], res=(1000, 1000))
# ------------------------------------------------------------------ render
sc_col, floor = L.studio(c)
fm = bpy.data.materials["floor"].node_tree.nodes["Principled BSDF"]; fm.inputs["Roughness"].default_value = 0.9; fm.inputs["Base Color"].default_value = (0.002, 0.0022, 0.0025, 1)
W_, H_ = (1280, 720) if LOW else (1920, 1080)
L.setup_render((W_, H_), samples=24 if LOW else 160)
bpy.context.scene.cycles.transparent_max_bounces = 16
bpy.context.scene.view_settings.exposure = -0.1
floor.location.z = -36.0
names = ONLY or list(V.keys())
bpy.context.scene.cycles.use_denoising = True
for vn in names:
    v = V[vn]
    layout("exploded" if v["layout"] == "exploded" else "assembled")
    bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = v["res"] or (W_, H_)
    for mn, mv in v["moves"].items(): OBJ[mn].location = BASE[mn][0] + Vector(mv)
    bpy.context.view_layer.update()
    apply_vis(v["vis"])
    for o in list(sc_col.objects):
        if o.type == 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)
    tgt = Vector(v["target"]); az, el, fw = v["cam"]; dist = fw * v["lens"] / 36.0
    camloc = tgt + Vector((dist * math.cos(math.radians(el)) * math.cos(math.radians(az)), dist * math.cos(math.radians(el)) * math.sin(math.radians(az)), dist * math.sin(math.radians(el))))
    v["cam_loc"] = list(camloc); cam = L.add_camera(sc_col, "cam", camloc, tgt, lens=v["lens"]); cam.data.shift_y = -0.05 if not vn.startswith("env_") else 0.0
    Dd = dist / 2.4
    floor.location.z = min(o.matrix_world.translation.z for o in OBJ.values() if not o.hide_render) - 36 if v["layout"] == "exploded" else -36.0
    floor.hide_render = v["nofloor"]
    if vn.startswith("env_"): floor.location.z = min(o.matrix_world.translation.z for o in OBJ.values() if not o.hide_render) - 0.4
    set_lights(sc_col, tgt, Dd * 1.3)
    if v['nofloor']:
        L.add_light(sc_col, 'under', 'AREA', (tgt.x + 60, tgt.y - 120, tgt.z - 200), tgt, 9 * 260 * 260 * 1.0, 260, (1.0, 0.98, 0.95))
        L.add_light(sc_col, 'under2', 'AREA', (tgt.x - 150, tgt.y + 60, tgt.z - 120), tgt, 4 * 260 * 260, 260, (0.8, 0.88, 1.0))
    bpy.context.scene.render.use_stamp = False
    bpy.context.view_layer.update()
    L.render_to(os.path.join(OUTD, vn + ".png"), cam)
    bpy.context.view_layer.update()
    meta = dict(view=vn, cam_loc=v['cam_loc'], title=v["title"], res=list(v['res'] or (W_, H_)),
                anchors=[dict(n=a[0], obj=a[1], xy=proj(bpy.context.scene, cam, W(a[1], a[2])), label=a[3], iface=a[4]) for a in v["anchors"]],
                lines=[dict(a=proj(bpy.context.scene, cam, W(l[0], l[1])), b=proj(bpy.context.scene, cam, W(l[2], l[3]))) for l in v["lines"]],
                visible=[n for n, o in OBJ.items() if not o.hide_render])
    json.dump(meta, open(os.path.join(OUTD, vn + ".json"), "w"), indent=1)
    print("RENDERED", vn)
if not ONLY and not LOW:
    layout("assembled")
    for n, o in OBJ.items():
        o.hide_render = GROUP[n] == 'env'; o.hide_viewport = GROUP[n] == 'env'   # AIOboard/markers = envelope-card only
    floor.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PDR, "blender", "PDR_Integration_scene.blend"), compress=True)
    print("SAVED")
