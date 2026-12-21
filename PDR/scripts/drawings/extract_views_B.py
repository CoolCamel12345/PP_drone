# Run via Mechanical/scripts/freecad/_runner.py (freecadcmd). Read-only: opens the FCStd, never saves.
# Projects the BRep of each printed Concept B body with TechDraw HLR (visible + hidden edges) into
# third-angle views (top/front/right) and an isometric, expressed in the part-local frame, mm.
import FreeCAD, TechDraw, json, math
import numpy as np
V = FreeCAD.Vector
OUT = "/Users/warrenschindler/Documents/PP_drone/PP_drone/PDR/mechanical/drawings/data/views_B.json"
doc = FreeCAD.openDocument("/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/freecad/concept_B_modular_industrial/PPDrone_Concept_B_Master.FCStd")
import Part
BODIES = {"BottomPlate": "BottomPlate", "TopPlate": "TopPlate", "Hatch": "Hatch", "Arm": "Arm", "MotorCassette": "Cassette", "Skid": "Skid"}
# view definitions: d = vector pointing from object toward viewer (TechDraw convention, verified by visual check)
VIEWS = {"top": (0, 0, 1), "front": (0, -1, 0), "right": (1, 0, 0), "iso": (1, -1, 1)}

def basis(d):
    d = np.array(d, float); d /= np.linalg.norm(d)
    look = -d
    z = np.array([0, 0, 1.0])
    up = z - np.dot(z, look) * look
    if np.linalg.norm(up) < 1e-6: up = np.array([0, 1.0, 0])  # top view: +y up
    up /= np.linalg.norm(up)
    right = np.cross(look, up)
    return right, up

def calib(d):
    """2x3 matrix M mapping 3D to TechDraw 2D for direction d, from projected axis lines."""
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
            pts = ed.discretize(Deflection=0.02)
        except Exception:
            pts = [v.Point for v in ed.Vertexes]
        q = [(T @ np.array([p.x, p.y])) for p in pts]
        out.append([[round(float(a), 4), round(float(b), 4)] for a, b in q])
    return out

res = {}
for part, objname in BODIES.items():
    shp = doc.getObject(objname).Shape
    res[part] = {}
    for vn, d in VIEWS.items():
        M = calib(d)
        right, up = basis(d)
        Wm = np.vstack([right, up])  # desired 2D = Wm @ p3d
        # p_plane = pinv(M) @ q ; desired = Wm @ p_plane
        T = Wm @ np.linalg.pinv(M)
        r = TechDraw.projectEx(shp, V(*d))
        res[part][vn] = {"vis": polylines(r[0], T) + polylines(r[1], T) + polylines(r[3], T),
                         "hid": polylines(r[5], T) + polylines(r[8], T),
                         "M": M.tolist(), "right": right.tolist(), "up": up.tolist()}
        print(part, vn, len(res[part][vn]["vis"]), len(res[part][vn]["hid"]))
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w"))
