# Read-only dump of the Concept B FreeCAD master: Params, bodies, assembly links. Run via Mechanical/scripts/freecad/_runner.py
import FreeCAD, json, os
OUT = "/Users/warrenschindler/Documents/PP_drone/PP_drone/PDR/supporting/mechanical/freecad_B_dump.json"
doc = FreeCAD.openDocument("/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/freecad/concept_B_modular_industrial/PPDrone_Concept_B_Master.FCStd")
res = {"params": [], "bodies": {}, "links": [], "sketches": {}, "features": {}}
sh = doc.getObject("Params")
if sh is None:
    sh = [o for o in doc.Objects if o.TypeId == "Spreadsheet::Sheet"][0]
cells = sh.getUsedCells()
rows = {}
for c in cells:
    r = int("".join(ch for ch in c if ch.isdigit())); col = "".join(ch for ch in c if ch.isalpha())
    try: v = sh.get(c)
    except Exception: v = None
    if hasattr(v, "UserString"): v = v.UserString
    rows.setdefault(r, {})[col] = v if isinstance(v, (int, float, str)) else str(v)
for r in sorted(rows): res["params"].append(rows[r])
for o in doc.Objects:
    if o.TypeId == "PartDesign::Body" and o.Shape and not o.Shape.isNull():
        bb = o.Shape.BoundBox
        res["bodies"][o.Name] = dict(label=o.Label, volume_mm3=o.Shape.Volume, bbox=[bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax])
        feats = []
        for f in o.Group:
            d = dict(name=f.Name, type=f.TypeId, label=f.Label)
            for a in ("Length", "Length2", "Type", "Radius", "Diameter", "Depth"):
                if hasattr(f, a):
                    try: d[a] = str(getattr(f, a))
                    except Exception: pass
            if f.TypeId == "Sketcher::SketchObject":
                geo = []
                for g in f.Geometry:
                    n = g.TypeId if hasattr(g, "TypeId") else type(g).__name__
                    if "Circle" in n: geo.append(dict(t="circle", c=[g.Center.x, g.Center.y], r=g.Radius))
                    elif "Line" in n: geo.append(dict(t="line", p1=[g.StartPoint.x, g.StartPoint.y], p2=[g.EndPoint.x, g.EndPoint.y]))
                    elif "Arc" in n: geo.append(dict(t="arc", c=[g.Center.x, g.Center.y], r=g.Radius, a0=g.FirstParameter, a1=g.LastParameter))
                d["geo"] = geo
                d["placement"] = [f.Placement.Base.x, f.Placement.Base.y, f.Placement.Base.z]
                d["support_normal_z"] = f.Placement.Rotation.multVec(FreeCAD.Vector(0, 0, 1)).z
            feats.append(d)
        res["features"][o.Name] = feats
for o in doc.Objects:
    if o.TypeId == "App::Link":
        lo = o.LinkedObject
        p = o.Placement
        res["links"].append(dict(name=o.Name, label=o.Label, target=lo.Name if lo else None, pos=[p.Base.x, p.Base.y, p.Base.z], rot_deg=p.Rotation.toEuler()))
json.dump(res, open(OUT, "w"), indent=1, default=str)
print("dumped", len(res["params"]), "params,", len(res["bodies"]), "bodies,", len(res["links"]), "links")
