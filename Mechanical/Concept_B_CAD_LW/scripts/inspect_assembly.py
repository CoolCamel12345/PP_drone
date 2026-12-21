"""Engineering inspection of the Concept B CAD assembly (geometry checks only; no structural/tolerance claims).
Outputs docs/inspection.json; docs/INSPECTION.md is written by make_inspection_md.py."""
import sys, os, json, math, itertools, time
sys.path.insert(0, os.path.join(os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD"), "scripts"))
import UtilsAssembly, JointObject
import FreeCAD as App, Part
from FreeCAD import Vector as V
R = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
env = json.load(open(R + "/docs/params_evaluated.json"))
I = json.load(open(R + "/docs/assembly_instances.json"))
doc = App.openDocument(R + "/assembly/PPDrone_ConceptB_Assembly.FCStd")
byn = {i["name"]: i for i in I}
S = {}
for i in I:
    lk = doc.getObject(i["name"])
    sh = lk.LinkedObject.Shape.copy()
    sh.Placement = lk.Placement.multiply(sh.Placement) if False else lk.Placement.multiply(lk.LinkedObject.Placement)
    S[i["name"]] = sh
printed = [i["name"] for i in I if i["kind"] == "part"]
purch = [i["name"] for i in I if i["kind"] == "purchased"]
hw = [i["name"] for i in I if i["kind"] == "hardware"]
out = {}

# ---------------- 1. interference (common volume) ----------------
t0 = time.time()
inter = []
names = list(S)
for a, b in itertools.combinations(names, 2):
    ba, bb = S[a].BoundBox, S[b].BoundBox
    if not ba.intersect(bb):
        continue
    try:
        c = S[a].common(S[b])
        v = c.Volume
    except Exception as e:
        v = -1
    if abs(v) > 1e-3:
        inter.append(dict(a=a, b=b, volume_mm3=round(v, 4), ka=byn[a]["kind"], kb=byn[b]["kind"]))
out["interference"] = inter
out["interference_seconds"] = round(time.time() - t0, 1)
print("interference pairs", len(inter), "in", out["interference_seconds"], "s")

# ---------------- 2. hole alignment / fastener through-hole ----------------
def axis_of(n):
    i = byn[n]
    pl = doc.getObject(n).Placement
    d = pl.Rotation.multVec(V(0, 0, -1))       # shank direction (screw local -z)
    return pl.Base, d
holes = []
for n in hw:
    i = byn[n]
    if not n.startswith("Screw"):
        continue
    p0, d = axis_of(n)
    L = float(i["part"].split("x")[-1])
    pend = p0 + d * L
    # parts pierced: sample axis points
    pierced = {}
    for p in printed + purch:
        sh = S[p]
        if not sh.BoundBox.intersect(Part.makeLine(p0, pend).BoundBox) and True:
            pass
        for k in range(1, int(L * 4)):
            pt = p0 + d * (k * 0.25)
            if sh.BoundBox.isInside(pt) and sh.isInside(pt, 1e-4, True):
                pierced.setdefault(p, 0)
                pierced[p] += 1
    # cylinder faces (holes) near the axis
    row = dict(fastener=n, screw=i["part"], parent=i["parent"], solid_on_axis={k: v * 0.25 for k, v in pierced.items()}, holes=[])
    for p in printed + purch:
        sh = S[p]
        if not sh.BoundBox.intersect(Part.makeLine(p0, pend).BoundBox):
            continue
        best = None
        for f in sh.Faces:
            su = f.Surface
            if su.__class__.__name__ != "Cylinder":
                continue
            r = su.Radius
            if r < 0.9 or r > 2.3:
                continue
            ax = su.Axis
            if abs(ax.dot(d)) < 0.9999:
                continue
            # distance from hole axis to screw axis
            dv = (su.Center - p0)
            dv = dv - ax * dv.dot(ax)
            dist = dv.Length
            # must overlap in extent along axis
            zs = [(v.Point - p0).dot(d) for v in f.Vertexes]
            if not zs or max(zs) < -0.01 or min(zs) > L + 0.01:
                continue
            if best is None or dist < best[0]:
                best = (dist, r, min(zs), max(zs))
        if best and best[0] < 1.0:
            row["holes"].append(dict(part=p, offset_mm=round(best[0], 5), hole_dia_mm=round(2 * best[1], 3), z_from=round(best[2], 3), z_to=round(best[3], 3)))
    holes.append(row)
out["holes"] = holes
print("hole rows", len(holes))

# ---------------- 3. motor axis / prop ----------------
mot = []
for q in ("FL", "FR", "RR", "RL"):
    m = doc.getObject("Motor_" + q).Placement
    ax = m.Rotation.multVec(V(0, 0, 1))
    c = doc.getObject("Cassette_" + q).Placement
    px = doc.getObject("Prop_" + q).Placement
    exp = (math.copysign(env["motor_xy"], m.Base.x), math.copysign(env["motor_xy"], m.Base.y))
    mot.append(dict(motor=q, axis=[round(v, 6) for v in ax], tilt_from_vertical_deg=round(math.degrees(math.acos(max(-1, min(1, ax.z)))), 6),
                    xy=[round(m.Base.x, 4), round(m.Base.y, 4)], expected_xy=[round(exp[0], 4), round(exp[1], 4)],
                    xy_offset_mm=round(math.hypot(m.Base.x - exp[0], m.Base.y - exp[1]), 5),
                    prop_axis_offset_mm=round(math.hypot(px.Base.x - m.Base.x, px.Base.y - m.Base.y), 5),
                    cassette_axis_offset_mm=round(math.hypot(c.Base.x - m.Base.x, c.Base.y - m.Base.y), 5),
                    prop_hub_bottom_z=round(px.Base.z, 3)))
out["motor_alignment"] = mot

# ---------------- 4. prop clearance ----------------
zprop = {}
pc = []
for q in ("FL", "FR", "RR", "RL"):
    P = S["Prop_" + q]
    env_bb = P.BoundBox
    # blade envelope disc z range = faces with large radius -> use bbox of the disc: hub z range [z0, z0+hub_t]; disc centred on hub
    pz0 = doc.getObject("Prop_" + q).Placement.Base.z
    disc_z0 = pz0 + env["prop_hub_t"] / 2 - env["prop_t"] / 2
    disc_z1 = disc_z0 + env["prop_t"]
    cx, cy = doc.getObject("Prop_" + q).Placement.Base.x, doc.getObject("Prop_" + q).Placement.Base.y
    row = dict(prop=q, disc_z=[round(disc_z0, 3), round(disc_z1, 3)], items=[])
    for n in printed + purch:
        if n.startswith("Prop_") and n.endswith(q):
            continue
        sh = S[n]
        d3 = P.distToShape(sh)[0]
        # plan clearance: 2D distance between prop disc circle and the part projected: sample min over vertices/edges
        # use a thin slab approach: project part to XY by common with a tall prism around disc
        slab = Part.makeCylinder(env["prop_d"] / 2, 400, V(cx, cy, -200))
        inside = sh.common(slab)
        vert = None
        plan = None
        if inside.Volume > 1e-6 or len(inside.Solids) > 0:
            # part under/over the disc footprint: vertical clearance = min over zone of |z gap|
            zmax_below = max([v.Z for v in inside.Vertexes]) if inside.Vertexes else None
            zmin_above = min([v.Z for v in inside.Vertexes]) if inside.Vertexes else None
            vert = dict(highest_point_under_footprint_z=round(zmax_below, 3), lowest_point_over_footprint_z=round(zmin_above, 3),
                        gap_below_disc_mm=round(disc_z0 - zmax_below, 3) if zmax_below is not None else None)
        # plan distance: min 2D distance from prop centre to the part minus disc radius (over whole part)
        pts = []
        for e in sh.Edges:
            for t in e.discretize(Number=20):
                pts.append(t)
        if pts:
            dmin = min(math.hypot(t.x - cx, t.y - cy) for t in pts)
            plan = round(dmin - env["prop_d"] / 2, 3)
        row["items"].append(dict(part=n, min_3d_distance_mm=round(d3, 3), plan_distance_vertices_minus_radius_mm=plan, vertical=vert))
    pc.append(row)
out["prop_clearance"] = pc

# ---------------- 5. battery / FC fit ----------------
def dist(a, b):
    return round(S[a].distToShape(S[b])[0], 3)
fit = dict(
    battery_to_tray_min_dist=dist("Battery", "BatteryTray"),
    battery_to_bottom_plate=dist("Battery", "BottomPlate"),
    battery_to_top_plate=dist("Battery", "TopPlate"),
    battery_to_struts={q: dist("Battery", "Strut_" + q) for q in ("FL", "FR", "RR", "RL")},
    battery_to_xt30=dist("Battery", "XT30_Lead"),
    aio_to_hatch=dist("AIO_FC", "Hatch"), aio_to_top_plate=dist("AIO_FC", "TopPlate"),
    aio_to_clamp_plates={q: dist("AIO_FC", "ClampPlate_" + q) for q in ("FL", "FR", "RR", "RL")},
    hatch_to_clamp_plates={q: dist("Hatch", "ClampPlate_" + q) for q in ("FL", "FR", "RR", "RL")},
    hatch_to_arm_clamp_screw_heads={n: dist("Hatch", n) for n in hw if n.startswith("Screw_M3x20")},
    xt30_to_bottom_plate=dist("XT30_Lead", "BottomPlate"),
    capacitor_to_top_plate=dist("Capacitor", "TopPlate"), capacitor_to_aio=dist("Capacitor", "AIO_FC"),
    tray_to_ground_clearance_mm=round(S["BatteryTray"].BoundBox.ZMin - min(S["Strut_%s" % q].BoundBox.ZMin for q in ("FL","FR","RR","RL")), 3),
    battery_in_tray_axis_gaps=dict(
        x_each_end=round((env["tray_in_L"] - env["battery_L"]) / 2, 3), y_each_side=round((env["tray_in_W"] - env["battery_W"]) / 2, 3),
        z_battery_top_to_plate_underside=round(S["Battery"].BoundBox.ZMax * -1 - 3.0 + 0, 3)),
    strap_gap_between_battery_top_and_flange=round((-3 - env["flange_t"]) - S["Battery"].BoundBox.ZMax, 3),
)
out["fit"] = fit

# ---------------- 6. fastener / tool access (cylinder ray test) ----------------
acc = []
tool_r = 2.0  # ASSUMPTION: driver shaft/neck clearance radius 2 mm; M3 socket heads need a 2.5 mm hex (BOM ANC-12 is 1.5 mm: UNRESOLVED)
for n in hw:
    if not n.startswith("Screw"):
        continue
    i = byn[n]
    pl = doc.getObject(n).Placement
    up = pl.Rotation.multVec(V(0, 0, 1))             # direction away from shank (tool side)
    r = tool_r
    k = env["m2_head_k"] if "M2" in i["part"] else env["m3_head_k"]
    start = pl.Base + up * k
    lo, hi = 0.0, 40.0
    others = [m for m in printed + purch + hw if m != n]
    def blocked(L):
        cyl = Part.makeCylinder(r, L, start - up * 0.0, up)
        for m in others:
            if not S[m].BoundBox.intersect(cyl.BoundBox):
                continue
            try:
                if S[m].common(cyl).Volume > 1e-3:
                    return m
            except Exception:
                pass
        return None
    first = blocked(hi)
    if first is None:
        free = 40.0
        blk = None
    else:
        for _ in range(12):
            mid = (lo + hi) / 2
            if blocked(mid):
                hi = mid
            else:
                lo = mid
        free = lo
        blk = blocked(hi)
    acc.append(dict(fastener=n, tool_side_dir=[round(v, 3) for v in up], free_length_mm=round(free, 2), first_blocker=blk, tool_radius_mm=round(r, 2)))
out["fastener_access"] = acc

# ---------------- 7. masses / CG ----------------
rho = 1.24e-3  # g/mm3 (PLA, assumption) as upper bound at 100 % infill
pub_mass = {"Motor": 9.1, "Prop": 1.18, "Battery": 62.0, "AIO_FC": 5.58, "XT30_Lead": 4.5, "Capacitor": 0.0, "Strap": 1.0}
rows = []
for i in I:
    sh = S[i["name"]]
    if i["kind"] == "part":
        m = sh.Volume * rho
        basis = "volume x 1.24 g/cm3, 100% infill upper bound (not slicer output)"
    elif i["kind"] == "purchased":
        key = [k for k in pub_mass if i["name"].startswith(k)][0]
        m = pub_mass[key]
        basis = ("ASSUMPTION 1 g per strap (not published)" if key == "Strap" else "published mass") if m else "not published (0 used)"
    else:
        m = 0.0
        basis = "fastener mass not modelled"
    c = sh.Solids[0].CenterOfMass
    rows.append(dict(name=i["name"], kind=i["kind"], mass_g=round(m, 3), basis=basis, com=[round(c.x, 3), round(c.y, 3), round(c.z, 3)], volume_mm3=round(sh.Volume, 2)))
M = sum(r["mass_g"] for r in rows)
cg = [sum(r["mass_g"] * r["com"][k] for r in rows) / M for k in range(3)]
zp = rows[[r["name"] for r in rows].index("Prop_FL")]["com"][2]
# hypothetical old layout: battery centre at (prop plane - 20.4 mm) => z shifted
bat = [r for r in rows if r["name"] == "Battery"][0]
old_bat_z = zp - 20.4
cg_old_z = (sum(r["mass_g"] * r["com"][2] for r in rows if r["name"] != "Battery") + bat["mass_g"] * old_bat_z) / M
out["mass_cg"] = dict(total_g_excluding_fasteners_wires=round(M, 2), cg_mm=[round(v, 2) for v in cg], rotor_plane_z=zp,
                      cg_below_rotor_plane_mm=round(zp - cg[2], 2), hypothetical_between_plates_battery_cg_z=round(cg_old_z, 2),
                      hypothetical_cg_below_rotor_plane_mm=round(zp - cg_old_z, 2), rows=rows,
                      printed_total_upper_bound_g=round(sum(r["mass_g"] for r in rows if r["kind"] == "part"), 2))
bb = None
for n in S:
    b = S[n].BoundBox
    bb = b if bb is None else (bb.add(b) or bb)
out["envelope"] = dict(x=[round(bb.XMin, 2), round(bb.XMax, 2)], y=[round(bb.YMin, 2), round(bb.YMax, 2)], z=[round(bb.ZMin, 2), round(bb.ZMax, 2)])
json.dump(out, open(R + "/docs/inspection.json", "w"), indent=1)
print("INSPECTION DONE", json.dumps(out["envelope"]), out["mass_cg"]["total_g_excluding_fasteners_wires"])
