"""Usage: Blender -b --python pdr_cg_B.py
Concept B mass / CG / inertia ESTIMATE from the Blender concept model + BOM.md placeholder masses. NOT validated."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdr_common import *
import bmesh
from mathutils import Matrix

c, meta, ex, sc_col, floor = build_B()
bpy.context.view_layer.update()
RHO = L.PLA_G_PER_MM3                # 1.24 g/cm3
ORIGIN = Vector((0.0, 0.0, 4.0))     # plate mid-plane (midway between plate mid-thicknesses -0.5 and 8.5)
SCEN = [("solid_100pct_upper_bound", 1.0), ("effective_40pct", 0.40), ("effective_25pct", 0.25)]

def mesh_moments(ob):
    """Return (V, first moment int x dV (3-vector), second moment int x x^T dV (3x3)), world coords, via signed tetra
    decomposition about the world origin (closed, consistently-oriented mesh assumed)."""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    V = 0.0; M1 = Vector((0, 0, 0)); M2 = Matrix.Diagonal((0, 0, 0)).to_3x3()
    for f in bm.faces:
        a, b, cc = [v.co.copy() for v in f.verts]
        v = a.dot(b.cross(cc)) / 6.0
        s = a + b + cc
        V += v; M1 += v * s / 4.0
        def outer(p, q): return Matrix(((p.x*q.x, p.x*q.y, p.x*q.z), (p.y*q.x, p.y*q.y, p.y*q.z), (p.z*q.x, p.z*q.y, p.z*q.z)))
        M2 += (v / 20.0) * (outer(a, a) + outer(b, b) + outer(cc, cc) + outer(s, s))
    bm.free()
    if V < 0: V, M1, M2 = -V, -M1, -M2
    return V, M1, M2

printed = []
for p in c.parts:
    if p["kind"] != "printed": continue
    V, M1, M2 = mesh_moments(p["obj"])
    printed.append(dict(name=p["obj"].name, V=V, M1=M1, M2=M2, vol_check=L.mesh_volume_mm3(p["obj"])))

def vec(v): return [round(v.x, 3), round(v.y, 3), round(v.z, 3)]
def pm(m, p): return Matrix(((p.x*p.x, p.x*p.y, p.x*p.z), (p.y*p.x, p.y*p.y, p.y*p.z), (p.z*p.x, p.z*p.y, p.z*p.z))) * m

def obj(n): return bpy.data.objects[n]
hw = []   # (name, mass_g, position, basis)
for t in ("FL", "FR", "RR", "RL"):
    m = obj(f"B_motor_{t}"); hw.append((f"motor_{t}", 9.1, m.location + Vector((0, 0, 9.2)), "motor body mid-height (9.2 mm above base); 9.1 g incl. leads per BOM.md"))
    pr = obj(f"B_prop_{t}"); hw.append((f"prop_{t}", 1.18, pr.location + Vector((0, 0, 1.15)), "prop hub mid-height; 1.18 g per BOM.md"))
hw.append(("FC_ESC_board", 5.6, bbox_center(obj("B_FC_ESC_stack_PLACEHOLDER")), "bbox centre of placeholder FC/ESC stack; 5.58 g (BETAFPV F4 AIO, BOM.md) - note placeholder model is a 2-board stack"))
hw.append(("battery", 62.0, bbox_center(obj("B_battery_PLACEHOLDER_64x28x20")), "bbox centre of placeholder 64x28x20 pack; 62 g (RDQ 3S 650 mAh, BOM.md)"))
hw.append(("wiring_fasteners_allowance", 15.0, ORIGIN.copy(), "15 g lumped allowance at plate mid-plane centre (assumption; spread over frame in reality)"))
mh = sum(h[1] for h in hw)

def totals(k):
    M = mh; M1 = sum((h[1] * h[2] for h in hw), Vector((0, 0, 0))); M2 = Matrix.Diagonal((0, 0, 0)).to_3x3()
    for h in hw: M2 += pm(h[1], h[2])
    mp = 0.0
    for pr_ in printed:
        w = RHO * k
        mp += pr_["V"] * w; M += pr_["V"] * w; M1 += pr_["M1"] * w; M2 += pr_["M2"] * w
    g = M1 / M
    # inertia about CG (g*mm^2): I = tr(C) 1 - C, with C second moment about CG
    C = M2 - pm(M, g)
    I = Matrix.Identity(3) * (C[0][0] + C[1][1] + C[2][2]) - C
    gr = g - ORIGIN
    return M, mp, gr, I

res = dict(method=(
    "Printed parts: exact closed-mesh volume, centroid and second moment from the Blender concept mesh (signed tetrahedra), "
    "uniform effective density = 1.24 g/cm3 x effective-fill factor (assumption; slicer-based mass NOT available). "
    "Hardware: point masses at model positions with BOM.md placeholder masses; point masses carry no own inertia. "
    "Strap, standoffs, screws and wiring are lumped in a 15 g allowance at the plate mid-plane centre. "
    "Origin: x,y = frame centre; z = 4.0 mm in model coordinates (mid-plane between the two plates). X forward, Y left, Z up."),
    origin_model_xyz_mm=vec(ORIGIN), density_g_per_cm3=1.24, scenarios={}, status="PRELIMINARY ESTIMATE - placeholders, not validated, not a weighed result")
res["hardware_items"] = [dict(item=h[0], mass_g=h[1], position_from_origin_mm=vec(h[2] - ORIGIN), basis=h[3]) for h in hw]
res["hardware_mass_g"] = round(mh, 2)
res["printed_parts"] = [dict(part=p_["name"], volume_mm3=round(p_["V"], 1), volume_check_mm3=round(p_["vol_check"], 1), mass_100pct_g=round(p_["V"] * RHO, 2),
                             centroid_from_origin_mm=vec(p_["M1"] / p_["V"] - ORIGIN)) for p_ in printed]
res["printed_volume_total_mm3"] = round(sum(p_["V"] for p_ in printed), 1)
for nm, k in SCEN:
    M, mp, gr, I = totals(k)
    sc_ = 1e-9   # g mm^2 -> kg m^2
    res["scenarios"][nm] = dict(effective_fill=k, printed_mass_g=round(mp, 2), total_mass_g=round(M, 2), cg_from_origin_mm=vec(gr),
        cg_z_below_prop_plane_mm=round((obj("B_prop_FL").location.z + 1.15 - ORIGIN.z) - gr.z, 2),
        Ixx_gmm2=round(I[0][0], 0), Iyy_gmm2=round(I[1][1], 0), Izz_gmm2=round(I[2][2], 0),
        Ixy_gmm2=round(I[0][1], 0), Ixz_gmm2=round(I[0][2], 0), Iyz_gmm2=round(I[1][2], 0),
        Ixx_kgm2=round(I[0][0] * sc_, 8), Iyy_kgm2=round(I[1][1] * sc_, 8), Izz_kgm2=round(I[2][2] * sc_, 8))
res["notes"] = ["Prop-plane reference z = prop hub centre (model z 31.15 mm) minus origin; positive value = CG below the rotor plane.",
    "Skid tubes are assumed PLA of the model volume (material TBD); strap treated as hardware in the allowance.",
    "No printed-part wall/infill model, no wire routing, no solder/adhesive, no motor internals, no battery lead mass beyond 62 g pack figure.",
    "Intended for first-order architecture/controls placeholders only; replace with weighed components and measured CG before any inertial parameters are used in simulation."]
json.dump(res, open(os.path.join(PDR, "supporting", "calculations", "cg_inertia_concept_B.json"), "w"), indent=1)

lines = ["# Concept B - mass, CG and inertia estimate (PRELIMINARY)", "",
"**Status:** PRELIMINARY ESTIMATE from concept geometry and placeholder hardware masses. Not validated, not weighed, not a released value.", "",
"Source script: `PDR/scripts/blender/pdr_cg_B.py` (rebuilds Concept B with `Mechanical/scripts/blender/concept_B.py`, read-only). Machine-readable results: `cg_inertia_concept_B.json`.", "",
"## Method", res["method"], "",
"## Hardware placeholders (BOM.md snapshot)", "| Item | Mass (g) | Position from origin x,y,z (mm) | Basis |", "|---|---|---|---|"]
for h in res["hardware_items"]:
    lines.append(f"| {h['item']} | {h['mass_g']} | {h['position_from_origin_mm']} | {h['basis']} |")
lines += ["", f"Hardware subtotal: **{res['hardware_mass_g']} g**", "", "## Printed parts (mesh volumes, 100% solid)", "| Part | Volume (mm3) | Mass at 100% (g) | Centroid from origin (mm) |", "|---|---|---|---|"]
for p_ in res["printed_parts"]:
    lines.append(f"| {p_['part']} | {p_['volume_mm3']} | {p_['mass_100pct_g']} | {p_['centroid_from_origin_mm']} |")
lines += ["", f"Total printed volume: **{res['printed_volume_total_mm3']} mm3**", "", "## Results by infill assumption (assumption labels, not slicer output)",
"| Scenario | Effective fill | Printed mass (g) | Total mass (g) | CG x,y,z from origin (mm) | CG below rotor plane (mm) | Ixx / Iyy / Izz (g mm2) | Ixx / Iyy / Izz (kg m2) |", "|---|---|---|---|---|---|---|---|"]
for nm, s_ in res["scenarios"].items():
    lines.append(f"| {nm} | {s_['effective_fill']} | {s_['printed_mass_g']} | {s_['total_mass_g']} | {s_['cg_from_origin_mm']} | {s_['cg_z_below_prop_plane_mm']} | {s_['Ixx_gmm2']:.0f} / {s_['Iyy_gmm2']:.0f} / {s_['Izz_gmm2']:.0f} | {s_['Ixx_kgm2']:.2e} / {s_['Iyy_kgm2']:.2e} / {s_['Izz_kgm2']:.2e} |")
lines += ["", "Products of inertia (g mm2) are in the JSON file; they are small for a nearly symmetric layout but not zero.", "", "## Caveats"] + [f"- {n}" for n in res["notes"]]
lines += ["- The 100% solid case is a geometric upper bound only; effective 40% and 25% are labelled assumptions with no supporting slicer run.", "- Origin z is the plate mid-plane (model z = 4.0 mm). Add 4.0 mm to the reported z to recover model coordinates."]
open(os.path.join(PDR, "supporting", "calculations", "cg_inertia_concept_B.md"), "w").write("\n".join(lines) + "\n")
print(json.dumps({k: v for k, v in res["scenarios"].items()}, indent=1))
print("vol mismatch max:", max(abs(p_["V"] - p_["vol_check"]) for p_ in printed))
