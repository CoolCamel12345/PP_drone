"""Build assembly/PPDrone_ConceptB_Assembly.FCStd : native Assembly (grounded chassis + Fixed joints) with external
part links, plus an Exploded App::Part (single Params.explode_factor). usage: PPD_SCRIPT=build_assembly.py fc.sh"""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD"), "scripts"))
from cb_helpers import *
from cb_params import PARAMS
from cb_assembly_data import *
import UtilsAssembly, JointObject
import FreeCAD as App

R = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
env = param_env()
ctx = Ctx("PPDrone_ConceptB_Assembly", PARAMS)
doc = ctx.doc
doc.saveAs(R + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
I = instances()
ev = lambda e: float(eval(str(e), {"__builtins__": {}}, dict(env, sqrt=__import__("math").sqrt)))

# ---- open parts
pdocs = {}
for p in sorted(set(i["part"] for i in I)):
    pdocs[p] = App.openDocument("%s/parts/%s.FCStd" % (R, p))

# ---- expected global placements (python composition of the joint frames)
def p1(i):
    r = App.Rotation(App.Vector(0, 0, 1), i["rotz"])
    if i["flip"]:
        r = r.multiply(App.Rotation(App.Vector(1, 0, 0), 180))
    return App.Placement(App.Vector(*[ev(c) for c in i["pos"]]), r)

byname = {i["name"]: i for i in I}
G = {}
for i in I:
    if i["parent"] is None:
        G[i["name"]] = p1(i)
    else:
        G[i["name"]] = G[i["parent"]] * p1(i)

# ---- native Assembly
asm = doc.addObject("Assembly::AssemblyObject", "Assembly")
asm.Label = "PPDrone_ConceptB_Assembly"
jg = asm.newObject("Assembly::JointGroup", "Joints")
links = {}
for i in I:
    lk = asm.newObject("App::Link", i["name"])
    lk.LinkedObject = pdocs[i["part"]].getObject(i["body"])
    lk.Label = i["name"]
    lk.Placement = G[i["name"]]
    links[i["name"]] = lk
doc.recompute()

def sub(i):
    b = pdocs[i["part"]].getObject(i["body"])
    return ["%s.%s.Face1" % (b.Name, b.Tip.Name), "%s.%s.Vertex1" % (b.Name, b.Tip.Name)]

t0 = time.time()
njoint = 0
for i in I:
    if i["parent"] is None:
        g = jg.newObject("App::FeaturePython", "Ground_" + i["name"])
        JointObject.GroundedJoint(g, links[i["name"]])
        continue
    par = byname[i["parent"]]
    j = jg.newObject("App::FeaturePython", "J_%s__%s" % (i["name"], i["parent"]))
    JointObject.Joint(j, 0)  # Fixed
    j.Reference1 = (links[i["parent"]], sub(par))
    j.Reference2 = (links[i["name"]], sub(i))
    j.Placement1 = p1(i)
    j.Placement2 = App.Placement()
    j.Detach1 = True
    j.Detach2 = True
    for ax, c in zip("xyz", i["pos"]):
        try:
            float(c)
        except ValueError:
            e = c
            import re
            e = re.sub(r"\b[A-Za-z_][A-Za-z0-9_]*\b", lambda m: ("Params." + m.group(0)) if m.group(0) in env else m.group(0), c)
            j.setExpression("Placement1.Base." + ax, e)
    njoint += 1
doc.recompute()
print("joints", njoint, "build s", round(time.time() - t0, 1))
t0 = time.time()
def solved_error():
    maxerr, worst = 0.0, None
    for i in I:
        d = (links[i["name"]].Placement.Base - G[i["name"]].Base).Length
        ang = links[i["name"]].Placement.Rotation.multiply(G[i["name"]].Rotation.inverted()).Angle
        ang = min(abs(ang), abs(2 * 3.141592653589793 - abs(ang)))
        if d + ang > maxerr:
            maxerr, worst = d + ang, i["name"]
    return maxerr, worst

for k in range(6):
    rc = asm.solve()
    doc.recompute()
    maxerr, worst = solved_error()
    print("solve pass", k, "rc", rc, "max solved-vs-expected placement error", maxerr, worst)
    if maxerr < 1e-6:
        break
print("solve s", round(time.time() - t0, 1))

# ---- Exploded configuration (App::Part of links; placement = assembled + Params.explode_factor * offset)
ex = doc.addObject("App::Part", "Exploded_View")
ex.Label = "Exploded_View (Params.explode_factor)"
groups = {}
for gname in ["Chassis", "BatterySystem", "Electronics", "LandingGear", "Hardware", "ArmModule_FL", "ArmModule_FR", "ArmModule_RR", "ArmModule_RL"]:
    gp = doc.addObject("App::Part", "X_" + gname)
    gp.Label = "Exploded_" + gname
    ex.addObject(gp)
    groups[gname] = gp
for i in I:
    lk = doc.addObject("App::Link", "X_" + i["name"])
    lk.LinkedObject = pdocs[i["part"]].getObject(i["body"])
    lk.Label = "X_" + i["name"]
    P = G[i["name"]]
    lk.Placement = P
    for ax, off, base in zip("xyz", i["expl"], (P.Base.x, P.Base.y, P.Base.z)):
        if abs(off) > 1e-9:
            lk.setExpression("Placement.Base." + ax, "%.6f mm + Params.explode_factor * %.4f mm" % (base, off))
    groups[i["group"]].addObject(lk)
ex.Visibility = False
for gp in groups.values():
    gp.Visibility = False
for i in I:
    doc.getObject("X_" + i["name"]).Visibility = False
doc.recompute()
bad = report_errors(doc)
print("ERRORS", bad[:5], len(bad))
doc.save()
json.dump({k: v for k, v in env.items() if k != "sqrt"}, open(R + "/docs/params_evaluated.json", "w"), indent=1)
json.dump([dict(name=i["name"], part=i["part"], body=i["body"], parent=i["parent"], group=i["group"], kind=i["kind"],
                pos_expr=i["pos"], rotz=i["rotz"], flip=i["flip"], explode_offset=i["expl"],
                expected_global_pos=[round(G[i["name"]].Base.x, 4), round(G[i["name"]].Base.y, 4), round(G[i["name"]].Base.z, 4)],
                expected_global_q=[round(v, 6) for v in G[i["name"]].Rotation.Q]) for i in I],
          open(R + "/docs/assembly_instances.json", "w"), indent=1)
print("SAVED assembly (pre-solve placements = expected)", len(I), "instances")
