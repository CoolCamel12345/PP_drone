"""Usage: Blender -b --python validate_meshes.py -- <A|B|C|D>
Re-opens the saved .blend, checks every printed part (manifold, volume > 0, bbox), and re-imports its STL
to confirm the exported file is readable and its volume matches. Writes comparison/validation_concept_X.json."""
import sys, os, json, bmesh, bpy
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TAG = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "blender", f"PPDrone_Concept_{TAG}.blend"))
rep = []
for ob in bpy.data.objects:
    if ob.type != 'MESH' or not ob.name.startswith(f"{TAG}_") or ob.name.endswith("_x"):
        continue
    if ob.hide_render and False:
        continue
    fn = os.path.join(ROOT, "stl", f"concept_{TAG}", ob.name + ".stl")
    if not os.path.exists(fn):
        continue            # only printed parts are exported
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    me.transform(ob.matrix_world)
    bm = bmesh.new(); bm.from_mesh(me)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = abs(bm.calc_volume())
    bb = [[min(v.co[i] for v in bm.verts) for i in range(3)], [max(v.co[i] for v in bm.verts) for i in range(3)]]
    bm.free(); bpy.data.meshes.remove(me)
    # re-import STL
    before = set(bpy.data.objects.keys())
    bpy.ops.wm.stl_import(filepath=fn)
    new = [bpy.data.objects[k] for k in set(bpy.data.objects.keys()) - before]
    ivol = None
    if new:
        bm2 = bmesh.new(); bm2.from_mesh(new[0].data); ivol = abs(bm2.calc_volume()); bm2.free()
        for n in new:
            bpy.data.objects.remove(n)
    rep.append(dict(part=ob.name, non_manifold_edges=nm, volume_mm3=round(vol, 1), stl_volume_mm3=None if ivol is None else round(ivol, 1),
                    stl_matches=(ivol is not None and abs(ivol - vol) <= 0.01 * max(vol, 1)),
                    bbox_mm=[[round(x, 1) for x in bb[0]], [round(x, 1) for x in bb[1]]], valid=(nm == 0 and vol > 0)))
out = dict(concept=TAG, parts=rep, all_valid=all(r["valid"] and r["stl_matches"] for r in rep), n=len(rep))
json.dump(out, open(os.path.join(ROOT, "comparison", f"validation_concept_{TAG}.json"), "w"), indent=1)
bad = [r for r in rep if not (r["valid"] and r["stl_matches"])]
print("VALIDATION", TAG, "parts", len(rep), "all_valid", out["all_valid"], "problems", [(b["part"], b["non_manifold_edges"], b["volume_mm3"]) for b in bad])
