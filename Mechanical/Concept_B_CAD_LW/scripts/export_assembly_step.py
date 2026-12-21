"""Export the whole assembly (all visible Link solids, assembled state) to STEP."""
import os, FreeCAD, Import, Part
ROOT = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
doc = FreeCAD.openDocument(ROOT + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
objs = [o for o in doc.Objects if o.TypeId == "App::Link" and o.Visibility and not any(p.Name.startswith("Exploded") for p in o.InList)]
print("links exported", len(objs))
Import.export(objs, ROOT + "/step/PPDrone_ConceptB_Assembly.step")
print("OK")
