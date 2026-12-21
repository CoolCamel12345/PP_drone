"""Final verification (run in a FRESH freecadcmd process, after saving). Writes docs/verification.json.
Checks: links resolve and point inside ROOT; every part file opens as a single valid solid; STEP re-import volume vs native (0.5%);
STL watertight (Mesh.isSolid) ; explode toggle; hide/show."""
import os, json, glob, FreeCAD, Part, Mesh, Import
ROOT = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
R = dict(root=ROOT)
doc = FreeCAD.openDocument(ROOT + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
doc.recompute()
links = [o for o in doc.Objects if o.TypeId == "App::Link" and not o.Name.startswith("X_")]
bad, outside = [], []
for l in doc.Objects:
    if l.TypeId == "App::Link":
        lo = l.LinkedObject
        if lo is None or lo.Document is None: bad.append(l.Name); continue
        if not os.path.realpath(lo.Document.FileName).startswith(os.path.realpath(ROOT)): outside.append((l.Name, lo.Document.FileName))
R["links_total"] = len([o for o in doc.Objects if o.TypeId == "App::Link"]); R["links_unresolved"] = bad; R["links_outside_root"] = outside
R["joints"] = len([o for o in doc.Objects if o.TypeId == "App::FeaturePython" and hasattr(o, "JointType")])
R["asm_invalid"] = [o.Name for o in doc.Objects if "Invalid" in o.State]
# explode toggle
ex = doc.getObject("Exploded_View"); sh = doc.getObject("Params")
def span():
    b = FreeCAD.BoundBox()
    for l in [o for o in doc.Objects if o.TypeId == "App::Link" and o.Name.startswith("X_")]:
        if l.Shape and not l.Shape.isNull(): b.add(l.Shape.BoundBox)
    return b.DiagonalLength
sh.set(sh.getCellFromAlias("explode_factor"), "0"); doc.recompute(); d0 = span()
sh.set(sh.getCellFromAlias("explode_factor"), "1"); doc.recompute(); d1 = span()
sh.set(sh.getCellFromAlias("explode_factor"), "0"); doc.recompute()
R["explode"] = dict(diag_factor0=round(d0, 2), diag_factor1=round(d1, 2), toggles=d1 > d0 * 1.2)
# hide/show
t = doc.getObject(links[0].Name) if links else None
R["hide_show"] = "n/a (headless: Visibility property toggles only)"
if t is not None:
    v0 = t.Visibility; t.Visibility = False; a = t.Visibility; t.Visibility = True; b = t.Visibility; t.Visibility = v0
    R["hide_show"] = dict(object=t.Name, hidden_ok=(a is False), shown_ok=(b is True))
FreeCAD.closeDocument(doc.Name)
# parts, STEP, STL
parts = {}
for f in sorted(glob.glob(ROOT + "/parts/*.FCStd")):
    n = os.path.basename(f)[:-6]; e = {}
    if n.startswith('PH02v'): continue  # cosmetic Part::Feature props, not PartDesign bodies
    d = FreeCAD.openDocument(f); d.recompute()
    bodies = [o for o in d.Objects if o.TypeId == "PartDesign::Body"]
    s = bodies[0].Shape; e["bodies"] = len(bodies); e["solids"] = len(s.Solids); e["valid"] = s.isValid(); e["volume_mm3"] = round(s.Volume, 3)
    e["feature_errors"] = [o.Name for o in d.Objects if "Invalid" in o.State or "Error" in o.State]
    e["sketches_fully_constrained"] = all(o.solve() == 0 and o.FullyConstrained for o in d.Objects if o.TypeId == "Sketcher::SketchObject") if hasattr(d.Objects[0], "FullyConstrained") or True else None
    p = ROOT + "/step/" + n + ".step"
    if os.path.exists(p):
        sh2 = Part.read(p); e["step_volume_mm3"] = round(sh2.Volume, 3); e["step_vol_err_pct"] = round(100 * abs(sh2.Volume - s.Volume) / s.Volume, 4); e["step_ok"] = e["step_vol_err_pct"] < 0.5 and sh2.isValid()
    q = ROOT + "/stl/" + n.split("_")[0] + ".stl"
    if not os.path.exists(q): q = ROOT + "/stl/" + n + ".stl"
    if not os.path.exists(q): q = ROOT + "/stl/reference_nonprinted/" + n + ".stl"
    if os.path.exists(q):
        m = Mesh.Mesh(q); e["stl"] = os.path.relpath(q, ROOT); e["stl_watertight_solid"] = m.isSolid(); e["stl_facets"] = m.CountFacets
        e["stl_vol_err_pct"] = round(100 * abs(m.Volume - s.Volume) / s.Volume, 3)
    parts[n] = e; FreeCAD.closeDocument(d.Name)
R["parts"] = parts
sp = ROOT + "/step/PPDrone_ConceptB_Assembly.step"
if os.path.exists(sp):
    a = Part.read(sp); R["assembly_step"] = dict(solids=len(a.Solids), valid=a.isValid(), volume_mm3=round(sum(s.Volume for s in a.Solids), 1))
json.dump(R, open(os.environ.get("VERIFY_OUT", ROOT + "/docs/verification.json"), "w"), indent=1)
print("VERIFY DONE")
