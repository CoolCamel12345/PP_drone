"""Shared helpers for PDR Concept B renders. Reuses Mechanical/scripts/blender builders (read-only).
Geometry is PRELIMINARY concept geometry; hardware dims are placeholders (BOM.md)."""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MECH = os.path.join(ROOT, "Mechanical", "scripts", "blender")
sys.path.insert(0, MECH)
import bpy
from mathutils import Vector
import ppd_lib as L
import concept_B

PDR = os.path.join(ROOT, "PDR")
RB = os.path.join(PDR, "renders", "B")
CAPTION = "Concept geometry - hardware dimensions are placeholders (BOM.md); not a released drawing"

def build_B():
    c = L.reset_scene("B")
    meta = concept_B.build(c)
    ex = L.build_exploded(c)
    sc_col, floor = L.studio(c)
    return c, meta, ex, sc_col, floor

def extents(c):
    allv = [v for p in c.parts for v in L.world_verts(p["obj"])]
    mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv)))
    mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
    return mn, mx

def ex_extents(c):
    pts = []
    for p in c.parts:
        lo, hi = L.bbox(p["obj"])
        for v in (lo, hi):
            pts.append(Vector(v) + Vector(p["explode"]))
    mn = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
    mx = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
    return mn, mx

def set_lights(sc_col, cen, D, scale=1.0):
    for o in list(sc_col.objects):
        if o.type == 'LIGHT':
            bpy.data.objects.remove(o, do_unlink=True)
    k = D * 1.8
    f = lambda e, d: e * d * d * scale
    L.add_light(sc_col, "key", 'AREA', (cen.x + k * 0.6, cen.y - k * 0.9, cen.z + k * 1.1), cen, f(13, k), D * 1.4, (1.0, 0.97, 0.93))
    L.add_light(sc_col, "rim", 'AREA', (cen.x - k * 1.0, cen.y + k * 0.5, cen.z + k * 0.7), cen, f(34, k), D * 0.8, (0.72, 0.84, 1.0))
    L.add_light(sc_col, "fill", 'AREA', (cen.x + k * 0.9, cen.y + k * 0.9, cen.z + k * 0.35), cen, f(2.5, k), D * 1.6, (1.0, 1.0, 1.0))
    L.add_light(sc_col, "top", 'AREA', (cen.x, cen.y, cen.z + k * 1.4), cen, f(4, k), D * 1.2, (1.0, 1.0, 1.0))

def proj(scene, cam, co):
    from bpy_extras.object_utils import world_to_camera_view
    W = scene.render.resolution_x; H = scene.render.resolution_y
    p = world_to_camera_view(scene, cam, Vector(co))
    return [round(p.x * W, 1), round((1 - p.y) * H, 1)]

def bbox_center(ob, extra=(0, 0, 0)):
    lo, hi = L.bbox(ob)
    return (Vector(lo) + Vector(hi)) / 2 + Vector(extra)
