"""Usage: Blender -b --python pdr_lineup.py -- [lowres]
Same-scale lineup of Concepts A-D, appended read-only from Mechanical/blender/PPDrone_Concept_<X>.blend
(built by the original concept scripts). Output: PDR/renders/concepts_lineup_base.png + lineup_tags.json"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdr_common import *
LOW = "lowres" in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
rowcol = bpy.data.collections.new("Lineup"); sc.collection.children.link(rowcol)
AZ = math.radians(32)
u = Vector((math.sin(AZ), math.cos(AZ), 0))      # row axis, perpendicular to horizontal view direction
view = Vector((math.cos(AZ), -math.sin(AZ), 0))  # horizontal direction camera -> from target
GAP = 228.0
infos = []
for i, tag in enumerate("ABCD"):
    path = os.path.join(ROOT, "Mechanical", "blender", f"PPDrone_Concept_{tag}.blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [f"{tag}_Assembled"]
    col = dst.collections[0]
    objs = list(col.all_objects)
    for o in objs:
        for cc in list(o.users_collection):
            cc.objects.unlink(o)
        rowcol.objects.link(o)
    bpy.data.collections.remove(col)
    bpy.context.view_layer.update()
    vs = [o.matrix_world @ v.co for o in objs if o.type == 'MESH' for v in o.data.vertices]
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    cxy = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, 0))
    tgt = u * ((i - 1.5) * GAP)
    off = Vector((tgt.x - cxy.x, tgt.y - cxy.y, -mn.z))
    for o in objs:
        o.location += off
    infos.append(dict(tag=tag, span=[round(x, 1) for x in (mx - mn)], center=[tgt.x, tgt.y, (mx.z - mn.z) / 2], top=mx.z - mn.z))
    # remove straggling lights/cameras if any
    for o in objs:
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)
c = L.Ctx("lineup")
sc_col, floor = L.studio(c, size=4500)
floor.location.z = -0.2
fm = bpy.data.materials["floor"].node_tree.nodes["Principled BSDF"]; fm.inputs["Roughness"].default_value = 0.9; fm.inputs["Base Color"].default_value = (0.002, 0.0022, 0.0025, 1)
W, H = (1280, 720) if LOW else (1920, 1080)
L.setup_render((W, H), samples=24 if LOW else 128)
cen = Vector((0, 0, 28))
dist = 3300
cam = L.add_camera(sc_col, "cam_lineup", cen + view * dist + Vector((0, 0, 850)), cen, lens=108)
sc.view_settings.exposure = -0.2
set_lights(sc_col, cen, 520)
L.set_stamp("PP DRONE  |  AIRFRAME CONCEPTS A-D  |  SAME SCALE  |  PRELIMINARY - CONCEPT GEOMETRY")
outdir = os.path.join(PDR, "renders" if not LOW else os.path.join("renders", "B", "_lowres"))
L.render_to(os.path.join(outdir, "concepts_lineup_base.png"), cam)
tags = []
for inf in infos:
    c0 = Vector(inf["center"])
    tags.append(dict(tag=inf["tag"], span_mm=inf["span"], x=proj(sc, cam, (c0.x, c0.y, 0))[0], y=proj(sc, cam, (c0.x, c0.y, 0))[1],
                     top_px=proj(sc, cam, (c0.x, c0.y, inf["top"]))[1]))
json.dump(dict(resolution=[W, H], tags=tags, note="all concepts placed on common ground plane; orientation identical; long-lens near-orthographic view"),
          open(os.path.join(outdir, "lineup_tags.json"), "w"), indent=1)
print("LINEUP DONE")
