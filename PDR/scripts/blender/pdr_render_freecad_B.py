"""Usage: Blender -b --python pdr_render_freecad_B.py -- [lowres]
Renders the FreeCAD parametric master of Concept B (Mechanical/freecad/..., read-only) after tessellation by
PDR/scripts/freecad/export_assembly_stl_B.py. Output: PDR/renders/B/freecad_master.png (engineered-geometry, CAD master)."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdr_common import *
LOW = "lowres" in sys.argv
c = L.reset_scene("FC")
d = os.path.join(PDR, "blender", "freecad_B_stl")
names = json.load(open(os.path.join(d, "names.json")))
objs = []
for n in names:
    bpy.ops.wm.stl_import(filepath=os.path.join(d, n + ".stl"))
    ob = bpy.context.selected_objects[0]
    ob.name = n
    if ob.name not in c.col.objects:
        for cc in list(ob.users_collection): cc.objects.unlink(ob)
        c.col.objects.link(ob)
    for p in ob.data.polygons: p.use_smooth = False
    key = "graphite"
    if "Motor" in n and "Cassette" not in n: key = "anodized"
    elif "PROPDISC" in n: key = "prop"
    elif "Battery" in n: key = "lipo"
    elif "FC_Stack" in n: key = "pcb"
    elif "Hatch" in n: key = "black"
    elif "Skid" in n or "Cassette" in n: key = "gunmetal"
    if key == "prop":
        pm_ = c.mats["prop"].copy(); pm_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.18
        ob.data.materials.append(pm_)
    else:
        ob.data.materials.append(c.mats[key])
    if key in ("graphite", "gunmetal", "black"):
        L.smooth(ob, 30)
    objs.append(ob)
bpy.context.view_layer.update()
vs = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))); mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
ctr = (mn + mx) / 2; D = max(mx - mn)
sc_col, floor = L.studio(c)
floor.location.z = mn.z - 0.2
fm = bpy.data.materials["floor"].node_tree.nodes["Principled BSDF"]; fm.inputs["Roughness"].default_value = 0.9; fm.inputs["Base Color"].default_value = (0.002, 0.0022, 0.0025, 1)
W, H = (1280, 720) if LOW else (1920, 1080)
L.setup_render((W, H), samples=24 if LOW else 128)
cam = L.add_camera(sc_col, "cam", (ctr.x + D * 2.05, ctr.y - D * 2.15, ctr.z + D * 1.4), ctr, lens=62)
set_lights(sc_col, ctr, D)
bpy.context.scene.view_settings.exposure = 0.3
L.set_stamp("PP DRONE  |  CONCEPT B  |  FREECAD PARAMETRIC MASTER  |  PRELIMINARY (PROPS = DISC PLACEHOLDERS)")
out = os.path.join(PDR, "renders", "B", "_lowres" if LOW else "")
L.render_to(os.path.join(out, "freecad_master.png"), cam)
print("FC DONE", [round(x, 1) for x in (mx - mn)])
