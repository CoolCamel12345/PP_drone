"""Run in the FreeCAD GUI: hide origin planes/axes/points in the assembly and every part file, save all."""
import FreeCAD as App, FreeCADGui as Gui
D = "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD/"
doc = App.openDocument(D + "assembly/PPDrone_ConceptB_Assembly.FCStd")
n = 0
for d in App.listDocuments().values():
    for o in d.Objects:
        if o.TypeId in ("App::Origin", "App::Plane", "App::Line", "App::Point"):
            o.Visibility = False; n += 1
            if o.ViewObject: o.ViewObject.Visibility = False
for d in App.listDocuments().values():
    d.recompute(); d.save()
App.setActiveDocument(doc.Name)
Gui.ActiveDocument.ActiveView.viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
open("/private/tmp/claude-501/s/211838393208/scratchpad/dat.txt", "w").write("hid %d in %d docs\n" % (n, len(App.listDocuments())))
