"""Build every part file. usage: PPD_SCRIPT=build_parts.py freecadcmd _runner.py   (env PARTS=name1,name2 to subset)"""
import sys, os, json, traceback
sys.path.insert(0, os.path.join(os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD"), "scripts"))
from cb_parts import *
import FreeCAD as App
sel = os.environ.get("PARTS")
allp = {}
allp.update(PRINTED); allp.update(PURCHASED); allp.update(HARDWARE)
names = sel.split(",") if sel else list(allp)
summary = {}
for n in names:
    try:
        ctx, body, fname, extra = allp[n]()
        info = save_part(ctx, body, fname, extra)
        if n in PRINTED:
            fn, ok = export_stl(body, fname)
            info["stl_manifold"] = ok
            print("STL", fn, ok)
        else:
            fn, ok = export_stl(body, fname, "/reference_nonprinted")
            info["stl_manifold"] = ok
        summary[n] = info["solid"]
        App.closeDocument(ctx.doc.Name)
    except Exception:
        print("FAILED", n)
        traceback.print_exc()
print("DONE", json.dumps({k: (v["valid"], v["solids"], v["volume_mm3"]) for k, v in summary.items()}))
