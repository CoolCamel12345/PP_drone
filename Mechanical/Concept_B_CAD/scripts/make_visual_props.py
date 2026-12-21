"""Cosmetic 3-blade prop models (visual only, NOT a performance or fit model). 76.49 mm dia, hub 9 mm x 5.5 mm, 4 mm bore."""
import FreeCAD as App, Part, math
from FreeCAD import Vector as V
D = "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD/"
R, HUB_D, HUB_T, BORE = 76.49 / 2, 9.0, 5.5, 4.0   # mm; z=0 at hub bottom, same as PH02
def section(r, chord, thick, pitch_deg, n=20):
    """Elliptical section in the plane x=r (chord along y, thickness along z), pitched about the radial x axis."""
    pts = []
    c, s = math.cos(math.radians(pitch_deg)), math.sin(math.radians(pitch_deg))
    for i in range(n):
        a = 2 * math.pi * i / n
        y, z = chord / 2 * math.cos(a), thick / 2 * math.sin(a)
        pts.append(V(r, y * c - z * s, HUB_T / 2 + y * s + z * c))
    pts.append(pts[0])
    return Part.makePolygon(pts)
secs = [section(3.5, 9, 2.2, 38), section(12, 11, 1.6, 28), section(24, 10, 1.2, 20), section(R - 1, 5.5, 0.9, 12)]
blade = Part.makeLoft(secs, True, False)
hub = Part.makeCylinder(HUB_D / 2, HUB_T)
body = hub
for k in range(3):
    b = blade.copy(); b.rotate(V(0, 0, 0), V(0, 0, 1), 120 * k); body = body.fuse(b)
body = body.cut(Part.makeCylinder(BORE / 2, HUB_T))
body = body.removeSplitter()
for tag, shp in (("CW", body), ("CCW", body.mirror(V(0, 0, 0), V(0, 1, 0)))):
    name = "PH02v_Prop_Visual_" + tag
    doc = App.newDocument(name)
    o = doc.addObject("Part::Feature", name); o.Shape = shp; doc.recompute()
    print(tag, "valid", shp.isValid(), "solids", len(shp.Solids), "vol mm3", round(shp.Volume, 1), "bbox", shp.BoundBox)
    doc.saveAs(D + "parts/%s.FCStd" % name)
    Part.export([o], D + "parts/%s.step" % name)
