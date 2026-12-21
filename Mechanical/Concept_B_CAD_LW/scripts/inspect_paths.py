"""Second inspection pass: minimum-clearance table, cable-path void continuity (rigid tube test), and an
automatically generated disassembly sequence (fastener access re-tested with predecessors removed)."""
import sys, os, json, math, itertools, time
sys.path.insert(0, os.path.join(os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD"), "scripts"))
import UtilsAssembly, JointObject
import FreeCAD as App, Part
from FreeCAD import Vector as V
R = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
env = json.load(open(R + "/docs/params_evaluated.json"))
I = json.load(open(R + "/docs/assembly_instances.json"))
INS = json.load(open(R + "/docs/inspection.json"))
doc = App.openDocument(R + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
byn = {i["name"]: i for i in I}
S = {}
for i in I:
    lk = doc.getObject(i["name"])
    sh = lk.LinkedObject.Shape.copy()
    sh.Placement = lk.Placement.multiply(lk.LinkedObject.Placement)
    S[i["name"]] = sh
solid_names = [i["name"] for i in I if i["kind"] != "hardware"]
out = {}

# ---------- A. minimum clearance (non-hardware pairs) ----------
contact, tight, others = [], [], []
t0 = time.time()
for a, b in itertools.combinations(solid_names, 2):
    ba, bb = S[a].BoundBox, S[b].BoundBox
    bbx = App.BoundBox(bb.XMin - 3, bb.YMin - 3, bb.ZMin - 3, bb.XMax + 3, bb.YMax + 3, bb.ZMax + 3)
    if not ba.intersect(bbx):
        continue
    d = S[a].distToShape(S[b])[0]
    row = dict(a=a, b=b, distance_mm=round(d, 3))
    if d < 1e-3:
        contact.append(row)
    elif d < 1.0:
        tight.append(row)
out["contacts"] = contact
out["tight_clearances_under_1mm"] = sorted(tight, key=lambda r: r["distance_mm"])
print("contacts", len(contact), "tight(<1mm)", len(tight), round(time.time() - t0, 1), "s")

# ---------- B. cable-path continuity (rigid tube through the voids) ----------
def tube(points, r):
    segs = []
    for p, q in zip(points[:-1], points[1:]):
        d = q - p
        if d.Length < 1e-6:
            continue
        segs.append(Part.makeCylinder(r, d.Length, p, d))
    for p in points[1:-1]:
        segs.append(Part.makeSphere(r, p))
    sh = segs[0]
    for s in segs[1:]:
        sh = sh.fuse(s)
    return sh

def path_len(pts):
    return sum((q - p).Length for p, q in zip(pts[:-1], pts[1:]))

paths = []
r_m = 1.25
for q, sx, sy in (("FL", 1, 1), ("FR", 1, -1), ("RR", -1, -1), ("RL", -1, 1)):
    pl = doc.getObject("Arm_" + q).Placement
    loc = lambda u, v, z: pl.multVec(V(u, v, z))
    zg = env["arm_t"] - env["groove_d"] / 2
    pts = [loc(env["motor_r"], 2.2, env["arm_t"] + env["cass_t"] + env["boss_h"] + 1.0),
           loc(env["motor_r"], 2.2, zg), loc(env["motor_r"], env["groove_y"], zg),
           loc(env["arm_r0"] - 1, env["groove_y"], zg), V(6 * sx, 6 * sy, 3.0), V(6 * sx, 6 * sy, 12.0)]
    tb = tube(pts, r_m)
    hits = []
    segs_hit = {}
    for n in solid_names:
        if n == "Motor_" + q:
            continue
        if not S[n].BoundBox.intersect(tb.BoundBox):
            continue
        v = S[n].common(tb).Volume
        if v > 1e-3:
            hits.append((n, round(v, 3)))
            for si, (p_, q_) in enumerate(zip(pts[:-1], pts[1:])):
                seg = tube([p_, q_], r_m)
                vv = S[n].common(seg).Volume
                if vv > 1e-3:
                    segs_hit.setdefault(n, []).append((si, round(vv, 2)))
    if segs_hit:
        print(q, "segment hits (segment index, mm3):", segs_hit)
    paths.append(dict(path="motor_lead_" + q, tube_dia_mm=2 * r_m, length_mm=round(path_len(pts), 1), published_lead_mm=120, hits=hits,
                      clear=(len(hits) == 0)))
# battery lead
r_b = 1.75
xs = -22.0
pts = [V(xs, 0, env["z_batt_top"] + env["xt30_H"] / 2), V(xs, 0, 3.0), V(-6, 6, 3.0), V(-6, 6, 12.0)]
tb = tube(pts, r_b)
hits = []
for n in solid_names:
    if n == "XT30_Lead":
        continue
    if S[n].BoundBox.intersect(tb.BoundBox):
        v = S[n].common(tb).Volume
        if v > 1e-3:
            hits.append((n, round(v, 3)))
paths.append(dict(path="battery_lead_XT30_to_AIO_window", tube_dia_mm=2 * r_b, length_mm=round(path_len(pts), 1), published_lead_mm=70, hits=hits, clear=(len(hits) == 0)))
out["cable_paths"] = paths
for p in paths:
    print(p["path"], p["clear"], p["hits"], p["length_mm"])

# ---------- C. disassembly sequence with access re-test ----------
pair = {}
for n in byn:
    if n.startswith("Screw_M3x20_clamp") or n.startswith("Screw_M3x10_cass") or n.startswith("Screw_M3x6_foot"):
        pair[n] = n.replace("Screw_M3x20", "Nut_M3").replace("Screw_M3x10", "Nut_M3").replace("Screw_M3x6", "Nut_M3")
    elif n.startswith("Screw_M3x6_tray"):
        pair[n] = n.replace("Screw_M3x6", "Nut_M3")
    elif n.startswith("Screw_M3x14_boss"):
        pair[n] = n.replace("Screw_M3x14", "Nut_M3")
    elif n.startswith("Screw_M3x8_hatch"):
        pair[n] = n.replace("Screw_M3x8", "Nut_M3")
    elif n.startswith("Screw_M2x7_fc"):
        pair[n] = n.replace("Screw_M2x7", "Nut_M2")
holder = {}
for h in INS["holes"]:
    holder[h["fastener"]] = set([x["part"] for x in h["holes"]]) | {h["parent"]}
screws = [n for n in byn if n.startswith("Screw")]
present = set(byn)
LMIN = 10.0   # ASSUMPTION: >= 10 mm free along the tool axis for a hex driver
TOOL_R = 2.0
def free_len(n):
    pl = doc.getObject(n).Placement
    up = pl.Rotation.multVec(V(0, 0, 1))
    k = env["m2_head_k"] if "M2" in byn[n]["part"] else env["m3_head_k"]
    start = pl.Base + up * k
    def blocked(L):
        cyl = Part.makeCylinder(TOOL_R, L, start, up)
        for m in present:
            if m == n or byn[m]["kind"] == "hardware" and m.startswith("Nut"):
                continue
            if not S[m].BoundBox.intersect(cyl.BoundBox):
                continue
            if S[m].common(cyl).Volume > 1e-3:
                return m
        return None
    if blocked(LMIN) is None:
        return LMIN, None
    lo, hi = 0.0, LMIN
    for _ in range(10):
        mid = (lo + hi) / 2
        if blocked(mid): hi = mid
        else: lo = mid
    return lo, blocked(hi)

dirs = [("+z", V(0, 0, 1)), ("-z", V(0, 0, -1)), ("+x", V(1, 0, 0)), ("-x", V(-1, 0, 0)), ("+y", V(0, 1, 0)), ("-y", V(0, -1, 0))]
for nm, (sx, sy) in (("diag(+,+)", (1, 1)), ("diag(+,-)", (1, -1)), ("diag(-,-)", (-1, -1)), ("diag(-,+)", (-1, 1))):
    dirs.append((nm, V(sx, sy, 0).normalize()))
def slide_ok(n, d, dist=110.0, step=4.0):
    sh = S[n]
    others = [m for m in present if m != n]
    cand = [m for m in others if S[m].BoundBox.intersect(App.BoundBox(sh.BoundBox.XMin - 1 + min(0, d.x * dist), sh.BoundBox.YMin - 1 + min(0, d.y * dist), sh.BoundBox.ZMin - 1 + min(0, d.z * dist),
                                                                       sh.BoundBox.XMax + 1 + max(0, d.x * dist), sh.BoundBox.YMax + 1 + max(0, d.y * dist), sh.BoundBox.ZMax + 1 + max(0, d.z * dist)))]
    for k in range(1, int(dist / step) + 1):
        mv = sh.copy()
        mv.translate(d * (k * step))
        for m in cand:
            if S[m].BoundBox.intersect(mv.BoundBox) and S[m].common(mv).Volume > 1e-3:
                return False
    return True

seq = []
removed_parts = set()
step_no = 0
guard = 0
while present and guard < 400:
    guard += 1
    progressed = False
    # screws with access
    for n in screws:
        if n in present:
            L, blk = free_len(n)
            if L >= LMIN:
                present.discard(n); step_no += 1
                nutn = pair.get(n)
                seq.append(dict(step=step_no, action="unscrew", item=n, tool_free_mm=round(L, 1)))
                if nutn and nutn in present:
                    present.discard(nutn)
                    seq.append(dict(step=step_no, action="  (captive nut falls free / lifts out of pocket)", item=nutn))
                progressed = True
    if progressed:
        continue
    # parts
    for n in [m for m in solid_names if m in present]:
        held = [s for s in screws if s in present and n in holder.get(s, set())]
        if held:
            continue
        for dn, d in dirs:
            if slide_ok(n, d):
                present.discard(n); step_no += 1
                seq.append(dict(step=step_no, action="remove", item=n, direction=dn))
                progressed = True
                break
        if progressed:
            break
    if not progressed:
        # report what is stuck
        stuck = {}
        for n in screws:
            if n in present:
                stuck[n] = free_len(n)
        seq.append(dict(step=None, action="STUCK", present=sorted(present), blocked_screws={k: [round(v[0], 1), v[1]] for k, v in stuck.items()}))
        break
out["disassembly_sequence"] = seq
out["disassembly_complete"] = len(present) == 0
json.dump(out, open(R + "/docs/inspection2.json", "w"), indent=1)
print("sequence steps", step_no, "complete", len(present) == 0)
