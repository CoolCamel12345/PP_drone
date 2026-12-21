"""FreeCAD side of the drawings: TechDraw HLR projections (visible + hidden edges) of each printed part and of the
assembly, plus measured features (bbox, cylindrical holes). Technique adapted from PDR/scripts/drawings/extract_views_B.py
(read-only reference). Writes docs/drawing_data.json. Dimensions in the sheets are derived from this + Params."""
import os, sys, json, math
sys.path.insert(0, os.path.join(os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD"), "scripts"))
import FreeCAD, TechDraw, Part
import numpy as np
import UtilsAssembly, JointObject
V = FreeCAD.Vector
R = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
VIEWS = {"top": (0, 0, 1), "front": (0, -1, 0), "right": (1, 0, 0), "iso": (1, -1, 1)}

def basis(d):
    d = np.array(d, float); d /= np.linalg.norm(d)
    look = -d
    z = np.array([0, 0, 1.0])
    up = z - np.dot(z, look) * look
    if np.linalg.norm(up) < 1e-6: up = np.array([0, 1.0, 0])
    up /= np.linalg.norm(up)
    right = np.cross(look, up)
    return right, up

def calib(d):
    M = np.zeros((2, 3))
    for i in range(3):
        e = [0, 0, 0]; e[i] = 1
        r = TechDraw.projectEx(Part.makeLine(V(0, 0, 0), V(*[10 * x for x in e])), V(*d))
        pts = []
        for c in r:
            if not c.isNull():
                for ed in c.Edges:
                    pts += [(v.Point.x, v.Point.y) for v in ed.Vertexes]
        if not pts: continue
        far = max(pts, key=lambda p: p[0] ** 2 + p[1] ** 2)
        M[:, i] = np.array(far) / 10.0
    return M

def polylines(comp, T):
    out = []
    if comp.isNull(): return out
    for ed in comp.Edges:
        try:
            pts = ed.discretize(Deflection=0.03)
        except Exception:
            pts = [v.Point for v in ed.Vertexes]
        q = [(T @ np.array([p.x, p.y])) for p in pts]
        out.append([[round(float(a), 3), round(float(b), 3)] for a, b in q])
    return out

def project(shp, hidden=True):
    res = {}
    for vn, d in VIEWS.items():
        M = calib(d)
        right, up = basis(d)
        T = np.vstack([right, up]) @ np.linalg.pinv(M)
        r = TechDraw.projectEx(shp, V(*d))
        res[vn] = {"vis": polylines(r[0], T) + polylines(r[1], T) + polylines(r[3], T),
                   "hid": (polylines(r[5], T) + polylines(r[8], T)) if hidden else []}
    return res

def holes(shp):
    out = []
    for f in shp.Faces:
        su = f.Surface
        if su.__class__.__name__ != "Cylinder":
            continue
        ax = su.Axis
        zs = [v.Point.dot(ax) for v in f.Vertexes]
        # concave (hole) if normal at centre points toward the axis
        try:
            u0, u1, v0, v1 = f.ParameterRange
            n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
            p = f.valueAt((u0 + u1) / 2, (v0 + v1) / 2)
            rad = (p - su.Center); rad = rad - ax * rad.dot(ax)
            concave = n.dot(rad) < 0
        except Exception:
            concave = True
        full = abs((u1 - u0) - 2 * math.pi) < 1e-3
        out.append(dict(axis=[round(a, 4) for a in ax], cx=round(su.Center.x, 4), cy=round(su.Center.y, 4), cz=round(su.Center.z, 4),
                        dia=round(2 * su.Radius, 4), concave=bool(concave), full=bool(full), z0=round(min(zs), 4), z1=round(max(zs), 4)))
    return out

data = {"parts": {}, "assembly": {}}
PARTS = ["CB01_BottomPlate", "CB02_TopPlate", "CB03_Hatch", "CB04_Arm", "CB05_MotorCassette", "CB06_ArmClampPlate",
         "CB07_LandingStrut", "CB08_Skid", "CB09_BatteryTray"]
BODY = {"CB01_BottomPlate": "BottomPlate", "CB02_TopPlate": "TopPlate", "CB03_Hatch": "Hatch", "CB04_Arm": "Arm",
        "CB05_MotorCassette": "MotorCassette", "CB06_ArmClampPlate": "ArmClampPlate", "CB07_LandingStrut": "LandingStrut",
        "CB08_Skid": "Skid", "CB09_BatteryTray": "BatteryTray"}
for p in PARTS:
    d = FreeCAD.openDocument("%s/parts/%s.FCStd" % (R, p))
    b = d.getObject(BODY[p])
    sh = b.Shape
    bb = sh.BoundBox
    data["parts"][p] = dict(views=project(sh), bbox=[bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax], volume=sh.Volume,
                            holes=holes(sh), features=[f.Name for f in b.Group if f.TypeId != "Sketcher::SketchObject"])
    print(p, [len(v["vis"]) for v in data["parts"][p]["views"].values()])
# assembly silhouettes
adoc = FreeCAD.openDocument(R + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
I = json.load(open(R + "/docs/assembly_instances.json"))
shapes = []
for i in I:
    if i["kind"] == "hardware":
        continue
    lk = adoc.getObject(i["name"])
    s = lk.LinkedObject.Shape.copy()
    s.Placement = lk.Placement.multiply(lk.LinkedObject.Placement)
    shapes.append(s)
comp = Part.makeCompound(shapes)
data["assembly"]["views"] = project(comp, hidden=False)
bb = comp.BoundBox
data["assembly"]["bbox"] = [bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax]
json.dump(data, open(R + "/docs/drawing_data.json", "w"))
print("drawing data written")
