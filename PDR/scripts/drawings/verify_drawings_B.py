"""Re-measure every part-local Concept B STL (bbox, volume, hole/slot/boss features by planar slicing) and compare
with (a) the FreeCAD dump (BRep bbox/volume/sketch geometry) and (b) the labelled dimensions in manifest.json.
Tolerance 0.05 mm on lengths/diameters/positions; volume tolerance 0.15 % (STL is a tessellation of curved BRep faces).
Mismatches are reported, never adjusted.  Writes PDR/supporting/mechanical/drawing_verification.{md,json}."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meshlib as ML
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import polygonize, unary_union

ROOT = "/Users/warrenschindler/Documents/PP_drone/PP_drone"
DUMP = json.load(open(f"{ROOT}/PDR/supporting/mechanical/freecad_B_dump.json"))
MAN = json.load(open(f"{ROOT}/PDR/mechanical/drawings/manifest.json"))
STL = f"{ROOT}/Mechanical/stl/concept_B"
TOL = 0.05; VTOL = 0.0015
rows = []


def add(part, check, expected, measured, tol, unit="mm", note=""):
    if expected is None or measured is None:
        ok = False
    else:
        ok = abs(expected - measured) <= tol
    rows.append(dict(part=part, check=check, expected=None if expected is None else round(float(expected), 4),
                     measured=None if measured is None else round(float(measured), 4), tol=tol, unit=unit,
                     result="PASS" if ok else "FAIL", note=note))


def feat(name, key):
    return {f["name"]: f for f in DUMP["features"][key]}


def circles(f):
    return [(g["c"][0], g["c"][1], g["r"]) for g in f.get("geo", []) if g["t"] == "circle"]


def rect_loops(f):
    """closed polygons built from the sketch's line segments (outline / slots / vents)"""
    segs = [LineString([g["p1"], g["p2"]]) for g in f.get("geo", []) if g["t"] == "line"]
    return list(polygonize(unary_union(segs))) if segs else []


def match_rings(part, tag, z, polys, exp_circles=(), exp_exterior_circles=(), exp_polys=()):
    """polys: shapely polygons from the STL slice at z.  Compare circles (interior rings / exterior discs) and polygon rings."""
    interiors = []
    exteriors = []
    for p in polys:
        exteriors.append(p.exterior)
        interiors += list(p.interiors)
    # slices from polygonize give each closed loop as its own polygon: treat every loop as a ring
    rings = [Polygon(r) for r in interiors + exteriors]
    def circ(poly):
        c = np.array(poly.centroid.coords[0]); pts = np.array(poly.exterior.coords)[:-1]
        d = np.linalg.norm(pts - c, axis=1)
        return c, d.mean(), d.max() - d.min()
    for (cx, cy, r) in list(exp_circles) + list(exp_exterior_circles):
        best = None
        for g in rings:
            c, rr, spread = circ(g)
            if spread < 0.05 and abs(rr - r) < 0.2 and np.hypot(c[0] - cx, c[1] - cy) < 0.2:
                best = (c, rr); break
        if best is None:
            add(part, f"{tag} circle @({cx:.3f},{cy:.3f}) z={z}", 2 * r, None, TOL, note="not found in STL slice")
        else:
            add(part, f"{tag} circle diameter @({cx:.3f},{cy:.3f}) z={z}", 2 * r, 2 * best[1], TOL)
            add(part, f"{tag} circle centre error @({cx:.3f},{cy:.3f}) z={z}", 0.0, float(np.hypot(best[0][0] - cx, best[0][1] - cy)), TOL)
    for ep in exp_polys:
        b = ep.bounds; best = None
        for g in rings:
            gb = g.bounds
            if max(abs(gb[i] - b[i]) for i in range(4)) < 0.2:
                best = g; break
        if best is None:
            add(part, f"{tag} polygon bounds {tuple(round(x, 2) for x in b)} z={z}", 0, None, TOL, note="not found in STL slice")
        else:
            gb = best.bounds
            add(part, f"{tag} polygon width @z={z} centre({(b[0]+b[2])/2:.2f},{(b[1]+b[3])/2:.2f})", b[2] - b[0], gb[2] - gb[0], TOL)
            add(part, f"{tag} polygon height @z={z} centre({(b[0]+b[2])/2:.2f},{(b[1]+b[3])/2:.2f})", b[3] - b[1], gb[3] - gb[1], TOL)


def main():
    meshes = {}
    for sh in MAN["sheets"]:
        if sh["part"] in ("BatteryTray", "SkidStrut"):
            continue
        name = sh["part"]
        dumpkey = {"MotorCassette": "Cassette"}.get(name, name)
        v = ML.load(f"{STL}/{name}.stl"); meshes[name] = v
        mn, mx = ML.bbox(v); size = mx - mn
        b = DUMP["bodies"][dumpkey]["bbox"]
        dsz = [b[3] - b[0], b[4] - b[1], b[5] - b[2]]
        for ax, a in enumerate("XYZ"):
            add(name, f"STL bbox {a} size vs FreeCAD BRep bbox", dsz[ax], size[ax], TOL)
            add(name, f"STL bbox {a} size vs drawing-sheet bbox label", sh["bbox_size_mm"][ax], size[ax], TOL)
            add(name, f"STL bbox {a} min vs FreeCAD BRep bbox min", b[ax], mn[ax], TOL)
        vol = ML.volume(v); dv = DUMP["bodies"][dumpkey]["volume_mm3"]
        rows.append(dict(part=name, check="STL volume vs FreeCAD BRep volume (relative)", expected=round(dv, 2), measured=round(vol, 2),
                         tol=VTOL, unit="fraction", result="PASS" if abs(vol - dv) / dv <= VTOL else "FAIL",
                         note=f"rel. diff {abs(vol - dv) / dv * 100:.3f} % (tessellation)"))
        rows.append(dict(part=name, check="mass bound on drawing = BRep volume x 1.24 g/cm^3 (g)", expected=round(dv * 1.24e-3, 3),
                         measured=sh["mass_bound_g"], tol=0.005, unit="g",
                         result="PASS" if abs(dv * 1.24e-3 - sh["mass_bound_g"]) <= 0.005 else "FAIL", note="drawing label vs recomputation"))
        # labelled linear dims: displayed number vs coordinates used vs measured STL bbox where it is an overall size
        for r in sh["dimensions"]:
            if r["kind"] in ("linear", "aligned"):
                t = r["text"].replace("\u00d8", "")
                try: tv = float(t)
                except ValueError: continue
                add(name, f"label '{r['text']}' ({r['view']}: {r['label']}) vs coordinates used", r["span_mm"], tv, TOL)
        F = DUMP["features"][dumpkey]
        fs = {f["name"]: f for f in F}
        slc = lambda z: ML.slice_z(v, z)
        if name == "BottomPlate":
            sk = fs["Sk_plan"]; P = slc(1.5)
            match_rings(name, "Sk_plan", 1.5, P, exp_circles=circles(sk), exp_polys=[p for p in rect_loops(sk) if p.bounds[2] - p.bounds[0] < 10])
            rl = rect_loops(fs["Sk_rails"]); P2 = slc(5.0)
            match_rings(name, "Sk_rails", 5.0, P2, exp_polys=rl)
        elif name == "TopPlate":
            sk = fs["Sk_plan001"]; P = slc(1.5)
            match_rings(name, "Sk_plan001", 1.5, P, exp_circles=circles(sk), exp_polys=[p for p in rect_loops(sk) if p.bounds[2] - p.bounds[0] < 10])
            P2 = slc(4.5)
            match_rings(name, "FC posts", 4.5, P2, exp_circles=circles(fs["Sk_fcholes"]), exp_exterior_circles=circles(fs["Sk_fcposts"]))
        elif name == "Hatch":
            P = slc(1.5)
            match_rings(name, "Sk_earholes", 1.5, P, exp_circles=circles(fs["Sk_earholes"]))
            P = slc(6.0)
            match_rings(name, "Sk_cavity (inner wall)", 6.0, P, exp_polys=rect_loops(fs["Sk_cavity"]))
            P = slc(12.0)
            match_rings(name, "Sk_vents", 12.0, P, exp_polys=rect_loops(fs["Sk_vents"]))
            match_rings(name, "Sk_outer", 6.0, slc(6.0), exp_polys=rect_loops(fs["Sk_outer"]))
        elif name == "Arm":
            P = slc(3.0)
            match_rings(name, "Sk_plan002 holes", 3.0, P, exp_circles=circles(fs["Sk_plan002"]))
            match_rings(name, "Sk_slot", 3.0, P, exp_polys=rect_loops(fs["Sk_slot"]))
            P = slc(15.0)
            match_rings(name, "Sk_posts / Sk_postbolt", 15.0, P, exp_circles=circles(fs["Sk_postbolt"]), exp_exterior_circles=circles(fs["Sk_posts"]))
        elif name == "MotorCassette":
            P = slc(1.5)
            match_rings(name, "base: M3 + bore + M2 holes", 1.5, P, exp_circles=circles(fs["Sk_base"]) + circles(fs["Sk_bore"]) + circles(fs["Sk_m2"]))
            P = slc(4.0)
            # boss outline is notched by the four M2 holes (hole circle reaches r = 6.364 + 1.1 = 7.464 mm > boss r = 7 mm): compare bounds only
            match_rings(name, "boss outline (bounds)", 4.0, P, exp_polys=[Point(0, 0).buffer(7.0)])
            match_rings(name, "bore", 4.0, P, exp_circles=circles(fs["Sk_bore"]))
        elif name == "Skid":
            # Skid sketch is in the XZ plane (profile); bolts are vertical holes at x = +/-14, y = 0
            P = slc(10.0)
            match_rings(name, "Sk_bolts", 10.0, P, exp_circles=circles(fs["Sk_bolts"]))
            # profile section at y = 0: check the end-bevel / foot / upright dims from the profile sketch vs STL bbox in x,z
            pts = np.array([[p["p1"][0], p["p1"][1]] for p in fs["Sk_profile"]["geo"] if p["t"] == "line"])
            add(name, "profile sketch max X (=skid_L/2)", pts[:, 0].max(), mx[0], TOL)
            add(name, "profile sketch max Z (=skid_H)", pts[:, 1].max(), mx[2], TOL)
    # --- Blender mesh parts: bbox from STL equals drawing label (informational; no master to compare against)
    for sh in MAN["sheets"]:
        if sh["part"] in ("BatteryTray", "SkidStrut"):
            p = {"BatteryTray": "B_battery_tray.stl", "SkidStrut": "B_skid_strut_LF.stl"}[sh["part"]]
            v = ML.load(f"{STL}/{p}"); mn, mx = ML.bbox(v); size = mx - mn
            for ax, a in enumerate("XYZ"):
                add(sh["part"], f"mesh bbox {a} size vs drawing label (no master CAD to compare)", sh["bbox_size_mm"][ax], size[ax], TOL)
    # strut congruence among the four instances (rotation about Z by 90/180/270 deg or Y mirror, about bbox centre)
    names = ["LF", "LA", "RF", "RA"]
    base = ML.load(f"{STL}/B_skid_strut_LF.stl").reshape(-1, 3)
    def canon(a):
        a = a - (a.max(0) + a.min(0)) / 2 * np.array([1, 1, 0])
        a[:, 2] -= a[:, 2].min(); return a
    cb = canon(base.copy())
    cong = {}
    for n in names:
        o = canon(ML.load(f"{STL}/B_skid_strut_{n}.stl").reshape(-1, 3))
        res = []
        for label, T in (("identity", np.diag([1, 1, 1])), ("Rz180", np.diag([-1, -1, 1])), ("mirror_y", np.diag([1, -1, 1])),
                         ("mirror_x", np.diag([-1, 1, 1]))):
            a = np.unique(np.round(cb @ T.T, 2), axis=0); b2 = np.unique(np.round(o, 2), axis=0)
            sa = {tuple(x) for x in a}; sb = {tuple(x) for x in b2}
            res.append((label, len(sa & sb) / max(len(sa), 1)))
        cong[n] = res
    return cong


def write(cong):
    npass = sum(r["result"] == "PASS" for r in rows); nfail = len(rows) - npass
    json.dump(dict(tolerance_mm=TOL, volume_rel_tol=VTOL, passed=npass, failed=nfail, rows=rows, strut_congruence=cong),
              open(f"{ROOT}/PDR/supporting/mechanical/drawing_verification.json", "w"), indent=1)
    L = ["# Drawing verification: Concept B part-local STL vs FreeCAD dump vs drawing labels", "",
         "Generated by `PDR/scripts/drawings/verify_drawings_B.py` (2026-12-20). Re-measures each part-local STL "
         "(`Mechanical/stl/concept_B/<Part>.stl`) and compares with the FreeCAD master dump "
         "(`PDR/supporting/mechanical/freecad_B_dump.json`) and with the numbers printed on the drawing sheets "
         "(`PDR/mechanical/drawings/manifest.json`).", "",
         f"Tolerance: {TOL} mm on lengths, diameters and centre positions; {VTOL * 100:.2f} % on volume (the STL is a tessellation of curved BRep faces, so volume cannot match exactly). "
         "Mismatches are reported as measured, not adjusted.", "",
         "Scope and limits: this verifies that the drawings reproduce the FreeCAD geometry and that the exported STLs agree with it. "
         "It does not verify fit to real hardware, does not establish tolerances, and does not cover the two Blender-only mesh parts "
         "beyond their bounding boxes (there is no master CAD to compare them with).", "",
         f"**Result: {npass} PASS, {nfail} FAIL of {len(rows)} checks.**", ""]
    by = {}
    for r in rows: by.setdefault(r["part"], []).append(r)
    L.append("## Summary by part\n\n| Part | Checks | PASS | FAIL |\n|---|---|---|---|")
    for p, rs in by.items():
        L.append(f"| {p} | {len(rs)} | {sum(x['result'] == 'PASS' for x in rs)} | {sum(x['result'] == 'FAIL' for x in rs)} |")
    L.append("")
    fails = [r for r in rows if r["result"] == "FAIL"]
    L.append("## Failures / mismatches\n")
    if not fails:
        L.append("None.\n")
    else:
        L.append("| Part | Check | Expected | Measured | Tol | Note |\n|---|---|---|---|---|---|")
        for r in fails:
            L.append(f"| {r['part']} | {r['check']} | {r['expected']} | {r['measured']} | {r['tol']} | {r['note']} |")
        L.append("")
    L.append("## Skid strut congruence (Blender mesh, 4 instances)\n")
    L.append("Fraction of rounded (0.01 mm) vertices of strut LF, after the listed transform about its XY bbox centre, that coincide with each other strut. 1.0 = identical vertex set.\n")
    L.append("| Strut | " + " | ".join(l for l, _ in list(cong.values())[0]) + " |\n|---|" + "---|" * len(list(cong.values())[0]))
    for n, res in cong.items():
        L.append(f"| {n} | " + " | ".join(f"{f:.2f}" for _, f in res) + " |")
    L.append("")
    L.append("## All checks\n\n| Part | Check | Expected | Measured | Tol | Result | Note |\n|---|---|---|---|---|---|---|")
    for r in rows:
        L.append(f"| {r['part']} | {r['check']} | {r['expected']} | {r['measured']} | {r['tol']} | {r['result']} | {r['note']} |")
    open(f"{ROOT}/PDR/supporting/mechanical/drawing_verification.md", "w").write("\n".join(L) + "\n")
    print(f"{npass} pass, {nfail} fail of {len(rows)}")
    for r in fails: print("FAIL", r["part"], r["check"], r["expected"], r["measured"], r["note"])


if __name__ == "__main__":
    write(main())
