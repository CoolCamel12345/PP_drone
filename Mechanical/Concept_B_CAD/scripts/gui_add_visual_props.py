"""Run in the FreeCAD GUI: add cosmetic prop models to the assembly, hide the swept-disc envelopes, save."""
import FreeCAD as App, FreeCADGui as Gui
D = "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD/"
doc = App.openDocument(D + "assembly/PPDrone_ConceptB_Assembly.FCStd")
asm = [o for o in doc.Objects if o.TypeId == "Assembly::AssemblyObject"][0]
src = {t: App.openDocument(D + "parts/PH02v_Prop_Visual_%s.FCStd" % t).getObject("PH02v_Prop_Visual_" + t) for t in ("CW", "CCW")}
for pos, tag in (("FL", "CCW"), ("FR", "CW"), ("RR", "CCW"), ("RL", "CW")):
    disc = asm.getObject("Prop_" + pos) or doc.getObject("Prop_" + pos)
    lk = doc.addObject("App::Link", "PropVisual_" + pos)
    lk.LinkedObject = src[tag]
    lk.Placement = disc.Placement
    lk.Label = "PropVisual_%s_%s (cosmetic)" % (pos, tag)
    asm.addObject(lk)
    lk.Visibility = True
    disc.Visibility = False
doc.recompute()
App.setActiveDocument(doc.Name)
Gui.ActiveDocument.ActiveView.viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
doc.save()
open("/private/tmp/claude-501/s/211838393208/scratchpad/pv.txt", "w").write("ok\n")
