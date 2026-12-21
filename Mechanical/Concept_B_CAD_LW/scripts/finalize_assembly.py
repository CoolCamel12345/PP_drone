"""Reopen the saved assembly (loads external part files), re-solve the joints, compare with the expected joint-frame
composition, save. (An in-process first solve gives a wrong strut orientation; a re-solve after reopening converges.)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD"), "scripts"))
import UtilsAssembly, JointObject
import FreeCAD as App
R = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
doc = App.openDocument(R + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
asm = doc.getObject("Assembly")
I = json.load(open(R + "/docs/assembly_instances.json"))
for k in range(4):
    rc = asm.solve()
    doc.recompute()
    worst, wn = 0, None
    for i in I:
        P = doc.getObject(i["name"]).Placement
        e = App.Placement(App.Vector(*i["expected_global_pos"]), App.Rotation(*i["expected_global_q"]))
        d = (P.Base - e.Base).Length
        a = P.Rotation.multiply(e.Rotation.inverted()).Angle
        a = min(a, 6.283185307179586 - a)
        if d + a > worst:
            worst, wn = d + a, i["name"]
    print("finalize pass", k, "rc", rc, "max solved-vs-expected error (mm + rad)", worst, wn)
    if worst < 1e-5:
        break
for i in I:
    P = doc.getObject(i["name"]).Placement
    i["global_pos"] = [round(P.Base.x, 4), round(P.Base.y, 4), round(P.Base.z, 4)]
    i["global_q"] = [round(v, 6) for v in P.Rotation.Q]
    i["joint_state"] = None if i["parent"] is None else ",".join(doc.getObject("J_%s__%s" % (i["name"], i["parent"])).State)
json.dump(I, open(R + "/docs/assembly_instances.json", "w"), indent=1)
doc.save()
print("FINALIZED max error", worst)
