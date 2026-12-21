"""Blender 5.x scene + renders for Concept B CAD (reads STL + docs/assembly_instances.json; reuses the read-only
look helpers in Mechanical/scripts/blender/ppd_lib.py). usage: Blender -b --python render_cb.py -- [norender] [only=hero,exploded,...]"""
import bpy, sys, os, json, math
from mathutils import Vector, Quaternion
ROOT = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
sys.path.insert(0, "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/scripts/blender")
import ppd_lib as L
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
only = [a.split("=")[1] for a in args if a.startswith("only=")]
only = only[0].split(",") if only else None
I = json.load(open(ROOT + "/docs/assembly_instances.json"))
c = L.reset_scene("CB")
c.col.name = "ConceptB_Assembled"
exp_col = bpy.data.collections.new("ConceptB_Exploded")
bpy.context.scene.collection.children.link(exp_col)
# translucent prop envelope
m = bpy.data.materials.new("prop_env"); m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.03, 0.035, 0.04, 1); b.inputs["Alpha"].default_value = 0.22; b.inputs["Roughness"].default_value = 0.4
c.mats["prop_env"] = m
for nm, col_, r_ in (("graphite", (0.13, 0.135, 0.145), 0.42), ("black", (0.035, 0.036, 0.04), 0.5)):
    bb_ = c.mats[nm].node_tree.nodes["Principled BSDF"]
    bb_.inputs["Base Color"].default_value = (*col_, 1); bb_.inputs["Roughness"].default_value = r_
MAT = {"CB01": "graphite", "CB02": "graphite", "CB03": "black", "CB04": "black", "CB05": "gunmetal", "CB06": "gunmetal",
       "CB07": "graphite", "CB08": "black", "CB09": "graphite", "PH01": "anodized", "PH02": "prop_env", "PH03": "lipo",
       "PH04": "pcb", "PH05": "black", "PH06": "gunmetal", "PH07": "black", "HW_M": "bronze"}
meshes = {}
def load(part):
    if part in meshes:
        return meshes[part]
    d = ROOT + "/stl/" if part.startswith("CB") else ROOT + "/stl/reference_nonprinted/"
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=d + part + ".stl")
    ob = [o for o in bpy.data.objects if o not in before][0]
    me = ob.data
    key = part[:4] if not part.startswith("HW") else "HW_M"
    me.materials.append(c.mats[MAT[key]])
    bpy.data.objects.remove(ob, do_unlink=True)
    meshes[part] = me
    return me
objs = {}
for i in I:
    me = load(i["part"])
    q = i["global_q"]
    for col, tag, off in ((c.col, "", (0, 0, 0)), (exp_col, "X_", i["explode_offset"])):
        ob = bpy.data.objects.new(tag + i["name"], me)
        ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = Quaternion((q[3], q[0], q[1], q[2]))      # FreeCAD (x,y,z,w) -> Blender (w,x,y,z)
        ob.location = Vector(i["global_pos"]) + Vector(off)
        col.objects.link(ob)
        if i["kind"] == "part":
            L.smooth(ob, 35)
            bm = ob.modifiers.new("bevel", 'BEVEL'); bm.width = 0.25; bm.segments = 2; bm.limit_method = 'ANGLE'; bm.angle_limit = math.radians(40)
        else:
            L.smooth(ob, 35)
        objs[tag + i["name"]] = ob
sc_col, floor = L.studio(c, size=1600)
floor.location.z = -39.4 - 0.2 + 0.2
exp_floor = floor
def bbox_of(col):
    pts = []
    for o in col.objects:
        for k in o.bound_box:
            pts.append(o.matrix_world @ Vector(k))
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx
def lights(cen, D):
    for o in list(sc_col.objects):
        if o.type == 'LIGHT':
            bpy.data.objects.remove(o, do_unlink=True)
    k = D * 1.8
    f = lambda e, d: e * d * d
    L.add_light(sc_col, "key", 'AREA', (cen.x + k * 0.6, cen.y - k * 0.9, cen.z + k * 1.1), cen, f(8, k), D * 1.4, (1.0, 0.97, 0.93))
    L.add_light(sc_col, "rim", 'AREA', (cen.x - k * 1.0, cen.y + k * 0.5, cen.z + k * 0.7), cen, f(40, k), D * 0.8, (0.72, 0.84, 1.0))
    L.add_light(sc_col, "fill", 'AREA', (cen.x + k * 0.9, cen.y + k * 0.9, cen.z + k * 0.35), cen, f(6, k), D * 1.6, (1.0, 1.0, 1.0))
    L.add_light(sc_col, "top", 'AREA', (cen.x, cen.y, cen.z + k * 1.4), cen, f(9, k), D * 1.2, (1.0, 1.0, 1.0))
L.setup_render((1920, 1080), samples=int(os.environ.get("CB_SAMPLES", "72")))
bpy.context.scene.view_settings.exposure = 0.6
L.set_stamp("Concept B CAD - preliminary geometry; purchased parts are placeholders; not analysed, not released")
os.makedirs(ROOT + "/renders", exist_ok=True)

def shoot(name, col, other, az, el, ortho=False, dist_k=2.3, zoom=1.0, target=None, lens=60):
    L.show(col, other)
    mn, mx = bbox_of(col)
    cen = (mn + mx) / 2 if target is None else Vector(target)
    D = (mx - mn).length
    floor.location.z = mn.z - 0.3
    floor.hide_render = el < 0
    bpy.context.scene.view_settings.exposure = -0.9 if el > 80 else (1.7 if abs(el) < 15 else (2.4 if el < 0 else 0.6))
    lights(cen, D)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    cam = L.add_camera(sc_col, "cam_" + name, cen + d * D * dist_k, cen, lens=lens, ortho=(D * 0.62 / zoom) if ortho else None)
    if ortho:
        cam.data.ortho_scale = D * 0.62 / zoom * 1.35
    L.render_to(ROOT + "/renders/ConceptB_CAD_%s.png" % name, cam)
    print("rendered", name)

views = [
    ("01_hero_assembled", c.col, exp_col, -55, 24, False, 1.9, 1.0, None, 55),
    ("02_exploded", exp_col, c.col, -50, 20, False, 1.75, 1.0, None, 55),
    ("03_iso_assembled", c.col, exp_col, -45, 35.264, True, 2.5, 1.0, None, 60),
    ("04_top", c.col, exp_col, 0, 90, True, 2.5, 1.0, None, 60),
    ("05_side", c.col, exp_col, -90, 0, True, 2.5, 1.0, None, 60),
    ("06_front", c.col, exp_col, 180, 0, True, 2.5, 1.0, None, 60),
    ("07_underside", c.col, exp_col, -40, -35, False, 1.9, 1.0, None, 55),
]
if "norender" not in args:
    for v in views:
        if only is None or any(o in v[0] for o in only):
            shoot(*v)
L.show(c.col, exp_col)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/renders/ConceptB_CAD_scene.blend")
print("saved blend")
