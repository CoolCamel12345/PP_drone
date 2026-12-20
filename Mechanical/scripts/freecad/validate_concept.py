"""Re-open a saved concept FCStd in a fresh process, recompute and validate. Usage:
PPD_CONCEPT=B PPD_SCRIPT=.../validate_concept.py freecadcmd _runner.py   (see validate.sh)"""
import glob, itertools, json, os, datetime
import FreeCAD as App
import Part

ROOT = "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical"
X = os.environ["PPD_CONCEPT"]
folder = glob.glob("%s/freecad/concept_%s_*" % (ROOT, X))[0]
fn = folder + "/PPDrone_Concept_%s_Master.FCStd" % X
doc = App.openDocument(fn)
doc.recompute()
res = {"concept": X, "file": fn, "date": datetime.date.today().isoformat(),
       "note": "Geometric checks only. Mass is an upper-bound geometric estimate (PLA 1.24 g/cm3, 100% infill), NOT slicer output. No structural/flight validation."}
checks = {}

errs = [(o.Name, list(o.State)) for o in doc.Objects if ("Invalid" in o.State or not o.isValid())]
checks["no_objects_in_error_after_reopen_recompute"] = {"pass": not errs, "detail": errs}

bodies = [o for o in doc.Objects if o.TypeId == "PartDesign::Body"]
bad_shape = []
bodyinfo = {}
for b in bodies:
    s = b.Shape
    ok = (not s.isNull()) and s.isValid() and s.Volume > 0 and len(s.Solids) == 1
    bb = s.BoundBox
    bodyinfo[b.Label] = {"valid_single_solid_vol>0": ok, "volume_mm3": round(s.Volume, 2),
                         "bbox_mm": [round(v, 2) for v in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)]}
    if not ok:
        bad_shape.append(b.Label)
checks["all_bodies_valid_single_solid_positive_volume"] = {"pass": not bad_shape, "detail": bad_shape}
res["bodies"] = bodyinfo

noop = []
for o in doc.Objects:
    if o.TypeId in ("PartDesign::Pocket", "PartDesign::Fillet", "PartDesign::Chamfer"):
        base = o.BaseFeature
        if base is not None and not (o.Shape.Volume < base.Shape.Volume - 1e-6):
            noop.append(o.Name)
    if o.TypeId == "PartDesign::Pad":
        base = o.BaseFeature
        if base is not None and not (o.Shape.Volume > base.Shape.Volume + 1e-6):
            noop.append(o.Name)
checks["every_pad_adds_and_pocket_fillet_removes_volume"] = {"pass": not noop, "detail": noop}

sk_status = {}
for o in doc.Objects:
    if o.TypeId == "Sketcher::SketchObject":
        sk_status[o.Name] = {"fully_constrained": bool(getattr(o, "FullyConstrained", False)),
                             "solve": o.solve(), "constraints": o.ConstraintCount}
under = [k for k, v in sk_status.items() if not v["fully_constrained"] or v["solve"] != 0]
checks["all_sketches_solved_and_fully_constrained"] = {"pass": not under, "detail": under}

asm = [o for o in doc.Objects if o.TypeId == "App::Part"][0]
links = [o for o in asm.Group if o.TypeId == "App::Link"]
printed, discs, phold = [], [], []
for l in links:
    sh = Part.getShape(l)
    if l.Label.startswith("PROPDISC"):
        discs.append((l.Label, sh))
    elif l.Label.startswith("PLACEHOLDER"):
        phold.append((l.Label, sh))
    else:
        printed.append((l.Label, sh))
allsh = [s for _, s in printed + discs + phold]
bb = allsh[0].BoundBox
for s in allsh[1:]:
    bb.add(s.BoundBox)
res["assembly_bbox_mm"] = {"x": [round(bb.XMin, 2), round(bb.XMax, 2)], "y": [round(bb.YMin, 2), round(bb.YMax, 2)],
                           "z": [round(bb.ZMin, 2), round(bb.ZMax, 2)], "L_W_H": [round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)]}
res["link_count"] = {"printed": len(printed), "propdiscs": len(discs), "placeholders": len(phold)}
checks["four_prop_discs_present"] = {"pass": len(discs) == 4, "detail": len(discs)}

# prop disc mutual gaps
gaps = {}
for (n1, s1), (n2, s2) in itertools.combinations(discs, 2):
    gaps["%s-%s" % (n1, n2)] = round(s1.distToShape(s2)[0], 2)
mg = min(gaps.values()) if gaps else None
res["prop_disc_gaps_mm"] = gaps
checks["prop_disc_min_gap_>=8mm"] = {"pass": mg is not None and mg >= 8.0, "detail": mg}

# printed structure vs disc
ov, dmin = [], 1e9
for (pn, ps), (dn, ds) in itertools.product(printed, discs):
    if not ps.BoundBox.intersect(ds.BoundBox):
        d = ps.distToShape(ds)[0]
    else:
        c = ps.common(ds)
        if c.Volume > 1e-6:
            ov.append((pn, dn, round(c.Volume, 3)))
        d = ps.distToShape(ds)[0]
    if d < dmin:
        dmin, dpair = d, (pn, dn)
checks["no_printed_part_intersects_prop_disc"] = {"pass": not ov, "detail": ov}
checks["printed_to_prop_disc_clearance_>=3mm"] = {"pass": dmin >= 3.0, "detail": {"min_mm": round(dmin, 2), "pair": dpair}}

# informational interferences (printed-printed, placeholder-printed)
inter = []
objs = printed + phold
for (n1, s1), (n2, s2) in itertools.combinations(objs, 2):
    if n1.startswith("PLACEHOLDER") and n2.startswith("PLACEHOLDER"):
        continue
    if not s1.BoundBox.intersect(s2.BoundBox):
        continue
    c = s1.common(s2)
    if c.Volume > 1.0:
        inter.append((n1, n2, round(c.Volume, 1)))
res["interferences_gt_1mm3_informational"] = inter

# printed volume / mass (per link instance)
vol = {}
for n, s in printed:
    vol[n] = round(s.Volume, 1)
tot = sum(vol.values())
res["printed_volume_mm3_per_instance"] = vol
res["printed_total_volume_cm3"] = round(tot / 1000.0, 2)
res["printed_mass_upper_bound_g_PLA_1.24_100pct_infill"] = round(tot / 1000.0 * 1.24, 1)
hw = {"motor_4x_g": "not estimated (candidate hardware)", "note": "Mass excludes electronics, motors, props, fasteners, battery."}
res["mass_note"] = hw
res["checks"] = checks
res["overall_pass"] = all(c["pass"] for c in checks.values())
json.dump(res, open("%s/validation_%s.json" % (folder, X), "w"), indent=2, default=str)
lines = ["Concept %s validation (%s) - geometric checks only" % (X, res["date"])]
for k, v in checks.items():
    lines.append("  [%s] %s  %s" % ("PASS" if v["pass"] else "FAIL", k, v["detail"] if not v["pass"] or not isinstance(v["detail"], list) else ""))
lines.append("  assembly L x W x H (mm): %s" % res["assembly_bbox_mm"]["L_W_H"])
lines.append("  printed volume %s cm3 -> upper-bound mass %s g (PLA, 100%% infill, geometric, not slicer)" % (res["printed_total_volume_cm3"], res["printed_mass_upper_bound_g_PLA_1.24_100pct_infill"]))
lines.append("  informational interferences (>1 mm3): %d  %s" % (len(inter), inter[:12]))
open("%s/validation_%s.txt" % (folder, X), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
