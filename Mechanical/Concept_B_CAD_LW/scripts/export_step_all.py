"""Export every part file and the assembly of CB_ROOT to STEP into OUT (env). Assembly: structural parts + hardware + purchased placeholders, no cosmetic props, no prop discs."""
import os, glob, FreeCAD as App, Import, Part
ROOT = os.environ["CB_ROOT"]; OUT = os.environ["OUT"]
os.makedirs(OUT + "/parts", exist_ok=True)
for f in sorted(glob.glob(ROOT + "/parts/*.FCStd")):
    n = os.path.basename(f)[:-6]
    if n.startswith("PH02v"): continue
    d = App.openDocument(f)
    bodies = [o for o in d.Objects if o.TypeId == "PartDesign::Body"]
    Import.export(bodies[:1], OUT + "/parts/%s.step" % n); App.closeDocument(d.Name)
d = App.openDocument(ROOT + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
asm = [o for o in d.Objects if o.TypeId == "Assembly::AssemblyObject"][0]
objs = [o for o in asm.Group if o.TypeId == "App::Link" and not o.Name.startswith(("PropVisual", "Prop_"))]
print("assembly links exported", len(objs))
Import.export(objs, OUT + "/PPDrone_ConceptB_Assembly.step")
