"""Run inside the FreeCAD GUI: attach joint view providers (headless build leaves them unset), then save."""
import FreeCAD as App, FreeCADGui as Gui, sys
sys.path.append("/Applications/FreeCAD.app/Contents/Resources/Mod/Assembly")
import JointObject
p = "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD/assembly/PPDrone_ConceptB_Assembly.FCStd"
doc = App.openDocument(p)
n = 0
for o in doc.Objects:
    if o.Name.startswith("J_") and o.ViewObject is not None:
        vp = JointObject.ViewProviderJoint(o.ViewObject); vp.attach(o.ViewObject); n += 1
    elif o.Name.startswith("Ground_") and o.ViewObject is not None:
        vp = JointObject.ViewProviderGroundedJoint(o.ViewObject); vp.attach(o.ViewObject); n += 1
doc.recompute()
doc.save()
App.Console.PrintMessage("joint views attached: %d\n" % n)
