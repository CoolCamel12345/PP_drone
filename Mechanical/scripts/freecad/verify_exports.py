"""Re-import every exported STEP and STL and report validity (run via verify_exports.sh)."""
import glob, json, os
import FreeCAD as App, Part, Mesh, Import
ROOT = "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical"
out = {}
for X in "ABCD":
    fn = "%s/step/PPDrone_Concept_%s_Master.step" % (ROOT, X)
    d = App.newDocument("chk" + X)
    Import.insert(fn, d.Name)
    shapes = [o.Shape for o in d.Objects if hasattr(o, "Shape") and not o.Shape.isNull() and o.Shape.Solids]
    sol = sum(len(s.Solids) for s in shapes)
    valid = all(s.isValid() for s in shapes)
    stl = {}
    for f in sorted(glob.glob("%s/stl/concept_%s/*.stl" % (ROOT, X))):
        if os.path.basename(f)[:2] in ("A_", "B_", "C_", "D_"):
            continue  # Blender-engineer files share this folder
        m = Mesh.Mesh(f)
        stl[os.path.basename(f)] = {"facets": m.CountFacets, "closed_solid": m.isSolid(), "volume_mm3": round(m.Volume, 1)}
    out[X] = {"step_objects_with_solids": len(shapes), "step_solids": sol, "step_all_valid": valid, "stl": stl}
    print(X, "STEP solids:", sol, "valid:", valid)
    for k, v in stl.items():
        print("   ", k, v)
json.dump(out, open(ROOT + "/freecad/export_verification.json", "w"), indent=2)
