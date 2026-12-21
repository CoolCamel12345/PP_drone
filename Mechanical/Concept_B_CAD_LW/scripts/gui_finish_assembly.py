"""Run in the FreeCAD GUI after a headless rebuild: attach joint views, show parts, hide joints/exploded/datums, add cosmetic props, save all."""
import FreeCAD as App, FreeCADGui as Gui, sys
sys.path.append("/Applications/FreeCAD.app/Contents/Resources/Mod/Assembly")
import JointObject
D = "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD_LW/"
doc = App.openDocument(D + "assembly/PPDrone_ConceptB_Assembly.FCStd")
asm = [o for o in doc.Objects if o.TypeId == "Assembly::AssemblyObject"][0]
for o in doc.Objects:
    if o.ViewObject is None: continue
    if o.Name.startswith("J_"): JointObject.ViewProviderJoint(o.ViewObject).attach(o.ViewObject)
    elif o.Name.startswith("Ground_"): JointObject.ViewProviderGroundedJoint(o.ViewObject).attach(o.ViewObject)
for o in asm.Group:
    if o.TypeId == "App::Link": o.Visibility = True
for o in doc.Objects:
    if o.Name.startswith(("J_", "Ground_", "X_")) or o.Name in ("Joints", "Exploded_View"): o.Visibility = False
src = {t: App.openDocument(D + "parts/PH02v_Prop_Visual_%s.FCStd" % t).getObject("PH02v_Prop_Visual_" + t) for t in ("CW", "CCW")}
for pos, tag in (("FL", "CCW"), ("FR", "CW"), ("RR", "CCW"), ("RL", "CW")):
    disc = doc.getObject("Prop_" + pos)
    lk = doc.addObject("App::Link", "PropVisual_" + pos); lk.LinkedObject = src[tag]; lk.Placement = disc.Placement
    lk.Label = "PropVisual_%s_%s (cosmetic)" % (pos, tag); asm.addObject(lk); lk.Visibility = True; disc.Visibility = False
for d in App.listDocuments().values():
    for o in d.Objects:
        if o.TypeId in ("App::Origin", "App::Plane", "App::Line", "App::Point"):
            o.Visibility = False
            if o.ViewObject: o.ViewObject.Visibility = False
for d in App.listDocuments().values():
    d.recompute(); d.save()
App.setActiveDocument(doc.Name)
Gui.ActiveDocument.ActiveView.viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
open("/private/tmp/claude-501/s/211838393208/scratchpad/fin.txt", "w").write("ok\n")
