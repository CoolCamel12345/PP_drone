"""Run in the FreeCAD GUI: show assembly parts, hide joints and exploded copies, iso fit, save."""
import FreeCAD as App, FreeCADGui as Gui
p = "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD/assembly/PPDrone_ConceptB_Assembly.FCStd"
doc = App.openDocument(p)
asm = [o for o in doc.Objects if o.TypeId == "Assembly::AssemblyObject"][0]
vis = 0
for o in asm.Group:
    if o.TypeId == "App::Link":
        o.Visibility = True; vis += 1
for o in doc.Objects:
    if o.Name.startswith("J_") or o.Name.startswith("Ground_") or o.Name == "Joints" or o.Name.startswith("X_") or o.Name == "Exploded_View":
        o.Visibility = False
doc.recompute()
Gui.ActiveDocument.ActiveView.viewIsometric()
Gui.SendMsgToActiveView("ViewFit")
doc.save()
open("/private/tmp/claude-501/s/211838393208/scratchpad/vis.txt", "w").write("visible links %d\n" % vis)
