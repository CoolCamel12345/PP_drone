import FreeCAD as App, json, os
R = os.environ["CB_ROOT"]
def vols(root):
    out = {}
    for n in ["CB01_BottomPlate","CB02_TopPlate","CB03_Hatch","CB04_Arm","CB05_MotorCassette","CB06_ArmClampPlate","CB07_LandingStrut","CB08_Skid","CB09_BatteryTray"]:
        f = root + "/parts/%s.FCStd" % n
        if os.path.exists(f):
            d = App.openDocument(f); b = [o for o in d.Objects if o.TypeId == "PartDesign::Body"][0]
            out[n] = b.Shape.Volume; App.closeDocument(d.Name)
    return out
qty = {"CB01_BottomPlate":1,"CB02_TopPlate":1,"CB03_Hatch":1,"CB04_Arm":4,"CB05_MotorCassette":4,"CB06_ArmClampPlate":4,"CB07_LandingStrut":4,"CB08_Skid":2,"CB09_BatteryTray":1}
res = {}
for tag, root in (("baseline", R.replace("_LW", "")), ("LW", R)):
    v = vols(root); res[tag] = {n: round(v[n] * 1.24e-3, 2) for n in v}
    res[tag]["TOTAL_printed_g"] = round(sum(v[n] * qty[n] for n in v) * 1.24e-3, 2)
d = App.openDocument(R + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
asm = [o for o in d.Objects if o.TypeId == "Assembly::AssemblyObject"][0]
import Part
zs = [l.Shape.BoundBox.ZMin for l in asm.Group if l.TypeId == "App::Link" and l.Name.startswith("Strut_")]
bb = None
for l in asm.Group:
    if l.TypeId == "App::Link":
        b = l.Shape.BoundBox; bb = b if bb is None else bb.add(b) or bb
res["LW_strut_foot_zmin_mm"] = round(min(zs), 2)
res["LW_tray_zmin_mm"] = round([l for l in asm.Group if l.Name == "BatteryTray"][0].Shape.BoundBox.ZMin, 2)
res["LW_assembly_bbox"] = str(bb)
print("RESULT", json.dumps(res))
