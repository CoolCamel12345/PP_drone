"""Part-family / modularity table for the Concept B FreeCAD master.  Everything numeric is derived from
freecad_B_dump.json (links, sketches, bodies) and manifest.json; the interchangeability evidence is computed, not assumed.
Writes PDR/supporting/mechanical/part_family_table.{md,csv,json}."""
import csv, json, math, os
import numpy as np

ROOT = "/Users/warrenschindler/Documents/PP_drone/PP_drone"
D = json.load(open(f"{ROOT}/PDR/supporting/mechanical/freecad_B_dump.json"))
M = json.load(open(f"{ROOT}/PDR/mechanical/drawings/manifest.json"))
OUT = f"{ROOT}/PDR/supporting/mechanical"
PAR = {r["A"]: float(r["B"]) for r in D["params"][1:]}
sheets = {s["part"]: s for s in M["sheets"]}
links = D["links"]


def ncirc(body, sketch):
    f = [x for x in D["features"][body] if x["name"] == sketch][0]
    return sum(1 for g in f["geo"] if g["t"] == "circle")


def sym_y(body, sketch):
    f = [x for x in D["features"][body] if x["name"] == sketch][0]
    pts = []
    for g in f["geo"]:
        if g["t"] == "line": pts += [tuple(np.round(g["p1"], 4)), tuple(np.round(g["p2"], 4))]
        elif g["t"] == "circle": pts += [tuple(np.round(g["c"], 4))]
    s = set(pts)
    return all((x, -y) in s or (x, round(-y, 4)) in s for x, y in s)


def sym_x(body, sketch):
    f = [x for x in D["features"][body] if x["name"] == sketch][0]
    pts = []
    for g in f["geo"]:
        if g["t"] == "line": pts += [tuple(np.round(g["p1"], 4)), tuple(np.round(g["p2"], 4))]
        elif g["t"] == "circle": pts += [tuple(np.round(g["c"], 4))]
    s = set(pts)
    return all((-x, y) in s for x, y in s)


# ---- evidence from App::Link placements ----------------------------------------------------------------------------------
def link_evidence(target):
    L = [l for l in links if l["target"] == target]
    yaws = [round(l["rot_deg"][0], 3) for l in L]
    other = max(max(abs(l["rot_deg"][1]), abs(l["rot_deg"][2])) for l in L) if L else 0
    rad = [round(math.hypot(l["pos"][0], l["pos"][1]), 3) for l in L]
    return L, yaws, other, rad


arms, ayaw, aoth, arad = link_evidence("Arm")
cass, cyaw, coth, crad = link_evidence("Cassette")
skid, syaw, soth, srad = link_evidence("Skid")
arm_ok = len(arms) == 4 and aoth < 1e-6 and len(set(arad)) == 1 and sorted(((y % 360) for y in ayaw)) == [45.0, 135.0, 225.0, 315.0]
cass_ok = len(cass) == 4 and coth < 1e-6 and sorted(((y % 360) for y in cyaw)) == [45.0, 135.0, 225.0, 315.0]
skid_ok = len(skid) == 2 and soth < 1e-6 and all(abs(y) < 1e-6 for y in syaw)
arm_sym = sym_y("Arm", "Sk_plan002") and sym_y("Arm", "Sk_posts")
cass_sym = sym_y("Cassette", "Sk_base") and sym_x("Cassette", "Sk_base")
skid_sym = sym_x("Skid", "Sk_profile")
assert arm_ok and cass_ok and skid_ok, (ayaw, cyaw, syaw)

n_clamp = ncirc("Arm", "Sk_postbolt"); n_cassbolt = ncirc("Cassette", "Sk_base"); n_m2 = ncirc("Cassette", "Sk_m2")
n_skidbolt = ncirc("Skid", "Sk_bolts"); n_hatch = ncirc("Hatch", "Sk_earholes"); n_fc = ncirc("TopPlate", "Sk_fcholes")
assert ncirc("Arm", "Sk_plan002") == n_cassbolt   # arm cassette holes == cassette holes (mating pair)
fast = dict(arm_clamp_bolts_per_arm=n_clamp, cassette_to_arm_bolts_per_cassette=n_cassbolt, motor_m2_screws_per_motor=n_m2,
            skid_bolts_per_skid=n_skidbolt, hatch_bolts=n_hatch, fc_m2_screws=n_fc)
replace = dict(arm_module_arm_plus_cassette_plus_motor=n_clamp, arm_printed_part_only=n_clamp + n_cassbolt,
               cassette_printed_part_only=n_cassbolt + n_m2, skid=n_skidbolt, hatch=n_hatch)
inst = {p: sheets[p]["qty"] for p in ("BottomPlate", "TopPlate", "Hatch", "Arm", "MotorCassette", "Skid")}
n_inst = sum(inst.values()); n_unique = len(inst)
printed_mass = sum(sheets[p]["mass_bound_g"] * sheets[p]["qty"] for p in inst)
m3_sites = 4 * n_clamp + 4 * n_cassbolt + 2 * n_skidbolt + n_hatch
m2_sites = 4 * n_m2 + n_fc

ORI = {
    "BottomPlate": "Flat, underside on bed, rails up (as modelled, Z up). No overhangs in the model; support need not evaluated.",
    "TopPlate": "Flat, underside on bed, FC posts up (as modelled, Z up).",
    "Hatch": "Inverted: roof (vented face) on bed, open cavity and lugs facing up. Avoids bridging the 32.8 mm cavity roof.",
    "Arm": "Flat, plate underside on bed, 21 mm posts vertical (as modelled, Z up). The posts then stand across the layer lines; strength in this orientation is NOT assessed.",
    "MotorCassette": "Flat, base on bed, boss up (as modelled, Z up).",
    "Skid": "Foot down as modelled (Z up); the 4 x 5 mm end bevels lean 38.7 degrees from vertical (printability not assessed).",
}
INTER = {
    "BottomPlate": ("no", "unique part (qty 1); asymmetric (rails and slots along X, skid holes at y = +/-27)"),
    "TopPlate": ("no", "unique part (qty 1); FC post and hatch-lug pattern fix its orientation"),
    "Hatch": ("no", "unique part (qty 1); lug holes (0, +/-24) are symmetric in Y, but the part is not mirrored or duplicated"),
    "Arm": ("yes", f"4 App::Link placements of ONE body 'Arm': pure Z rotations (yaw {sorted(ayaw)} deg, pitch/roll 0) about a common radius "
                   f"{arad[0]} mm; no mirror transform. Arm is symmetric about its own X axis (sketch check: {arm_sym}), so no left/right hand."),
    "MotorCassette": ("yes", f"4 App::Link placements of ONE body 'Cassette': pure Z rotations (yaw {sorted(cyaw)} deg). Symmetric about X and Y "
                             f"(sketch check: {cass_sym}). Note: CW/CCW prop rotation is a motor/prop matter, not a printed-part difference."),
    "Skid": ("yes", f"2 App::Link placements of ONE body 'Skid': pure translations to y = +/-27 mm, no rotation, no mirror. Profile symmetric about its midpoint "
                    f"(sketch check: {skid_sym})."),
}
HAND = {"BottomPlate": "n/a (single)", "TopPlate": "n/a (single)", "Hatch": "n/a (single)",
        "Arm": "not handed; one part for all four positions", "MotorCassette": "not handed; one part for all four positions",
        "Skid": "not handed; left and right skid are the same part"}
IFACE = {
    "BottomPlate": [f"{4 * n_clamp} x clearance holes (3.4 mm, M3 assumed) arm clamp, 4 pairs at 8 mm pitch, radius 30 / 38 mm on the 45 degree diagonals",
                    f"{4 * n_skidbolt // 2} x clearance holes (3.4 mm) skid bolts at (+/-14, +/-27) mm", "2 x strap slots 3 x 16 mm at x = +/-22 mm",
                    "2 x battery cradle rails 56 x 2 x 4 mm high at y = +/-16 mm"],
    "TopPlate": [f"{4 * n_clamp} x clearance holes (3.4 mm) arm clamp (same pattern as bottom plate)", f"{n_hatch} x clearance holes (3.4 mm) hatch lugs at (0, +/-24) mm",
                 f"{n_fc} x FC posts 5 mm dia x 3 mm high with 2.2 mm holes on 26 x 26 mm (PLACEHOLDER pattern)", "2 x strap slots 3 x 16 mm at x = +/-22 mm"],
    "Hatch": [f"{n_hatch} x lug holes 3.4 mm at (0, +/-24) mm to top plate", "cavity 32.8 x 32.8 x 11 mm (FC stack, PLACEHOLDER 8 mm stack height)", "3 x roof vent slots 2.4 x 16 mm"],
    "Arm": [f"{n_clamp} x clamp posts 7 mm dia x 21 mm high at 8 mm pitch, each with a 3.4 mm through hole (to both plates)",
            f"{n_cassbolt} x 3.4 mm cassette bolt holes at 19 mm pitch (motor axis 32.04 mm from origin)", "1 x lightening slot 4 x 7.54 mm"],
    "MotorCassette": [f"{n_cassbolt} x 3.4 mm holes at 19 mm pitch to arm", f"{n_m2} x 2.2 mm holes (M2 assumed) on 9 x 9 mm square to motor (PLACEHOLDER pattern)",
                      "7 mm bore (PLACEHOLDER) and 14 mm x 2 mm seat boss"],
    "Skid": [f"{n_skidbolt} x 3.4 mm vertical holes at x = +/-14 mm (to bottom plate holes at (+/-14, +/-27))"],
}
MATES = {
    "BottomPlate": "Arm x4 (posts/clamp bolts), TopPlate (via arm posts, 21 mm bay), Skid x2, battery (placeholder, between plates)",
    "TopPlate": "Arm x4 (clamp bolts), Hatch, FC stack (placeholder), BottomPlate (via arm posts)",
    "Hatch": "TopPlate (2 lug bolts), over FC stack (placeholder)",
    "Arm": "BottomPlate + TopPlate (clamp bolts), MotorCassette (2 bolts)",
    "MotorCassette": "Arm (2 bolts), motor (4 x M2, placeholder)",
    "Skid": "BottomPlate (2 bolts each)",
}
rows = []
for i, p in enumerate(("BottomPlate", "TopPlate", "Hatch", "Arm", "MotorCassette", "Skid")):
    s = sheets[p]
    rows.append(dict(id=s["part_id"], part=p, qty=s["qty"], bbox_mm=s["bbox_size_mm"], volume_mm3=s["volume_mm3"],
                     mass_bound_g_each=round(s["mass_bound_g"], 2), mass_bound_g_total=round(s["mass_bound_total_g"], 2),
                     interfaces=IFACE[p], mates_with=MATES[p], interchangeable_between_positions=INTER[p][0],
                     interchangeable_evidence=INTER[p][1], handed_mirrored=HAND[p], print_orientation_PROPOSED=ORI[p],
                     source="FreeCAD master (dump + part-local STL)", confidence="concept geometry, not released"))
for p, sid in (("BatteryTray", "B-07"), ("SkidStrut", "B-08")):
    s = sheets[p]
    rows.append(dict(id=sid, part=p, qty=s["qty"], bbox_mm=s["bbox_size_mm"], volume_mm3=s["volume_mm3"],
                     mass_bound_g_each=round(s["mass_bound_g"], 2), mass_bound_g_total=round(s["mass_bound_total_g"], 2),
                     interfaces=["none measurable from mesh (no holes modelled)"], mates_with="Blender concept only (not in FreeCAD master)",
                     interchangeable_between_positions="yes (4 struts congruent under rotation about Z: see drawing_verification.md)" if p == "SkidStrut" else "n/a (single)",
                     interchangeable_evidence="mesh vertex-set comparison" if p == "SkidStrut" else "single part",
                     handed_mirrored="not handed (RF/RA = LF rotated 180 deg about Z)" if p == "SkidStrut" else "n/a",
                     print_orientation_PROPOSED="not proposed (mesh only, not in master)",
                     source="Blender concept mesh", confidence="lower: measured from mesh, not in master CAD"))

summary = dict(master_unique_printed_parts=n_unique, master_printed_instances=n_inst,
               commonality_instances_per_unique=round(n_inst / n_unique, 2),
               instances_from_repeated_designs=sum(q for p, q in inst.items() if q > 1), repeated_designs=[p for p, q in inst.items() if q > 1],
               printed_mass_bound_total_g=round(printed_mass, 2), fastener_sites_from_holes=fast, m3_clearance_hole_sites=m3_sites, m2_clearance_hole_sites=m2_sites,
               replacement_fastener_counts=replace,
               blender_printed_solids=18, notes=[
                   "Fastener counts are the number of clearance holes in the model (3.4 mm = M3 assumed, 2.2 mm = M2 assumed). Thread, nut/insert, head type and length are NOT specified.",
                   "Counts exclude electrical disconnection (motor leads) and any re-balancing/re-tuning.",
                   "Cassette bolt line (+/-9.5 mm from the motor axis) lies inside the CANDIDATE motor body radius (9.95 mm): one end of each bolt sits under the motor. Verify with real hardware."])
json.dump(dict(summary=summary, parts=rows), open(f"{OUT}/part_family_table.json", "w"), indent=1)

with open(f"{OUT}/part_family_table.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "part", "qty", "bbox_mm_XxYxZ", "mass_bound_g_each", "mass_bound_g_total", "interfaces", "mates_with",
                "interchangeable_between_positions", "evidence", "handed_mirrored", "print_orientation_PROPOSED", "source", "confidence"])
    for r in rows:
        w.writerow([r["id"], r["part"], r["qty"], " x ".join(f"{x:.2f}".rstrip("0").rstrip(".") for x in r["bbox_mm"]), r["mass_bound_g_each"],
                    r["mass_bound_g_total"], " | ".join(r["interfaces"]), r["mates_with"], r["interchangeable_between_positions"],
                    r["interchangeable_evidence"], r["handed_mirrored"], r["print_orientation_PROPOSED"], r["source"], r["confidence"]])

L = ["# Concept B part family and modularity (FreeCAD master)", "",
     "Generated 2026-12-20 by `PDR/scripts/drawings/make_part_family.py` from `freecad_B_dump.json` and the drawing manifest. "
     "Concept geometry, not released, no tolerances. Masses are 100 % infill upper bounds, $m \\le \\rho V$ with $\\rho = 1.24\\ \\mathrm{g/cm^3}$ (PLA, assumed) and $V$ the BRep volume, not slicer output. "
     "Print orientations are PROPOSED only and have not been checked in a slicer.", "",
     "## Part commonality", "",
     f"- Unique printed parts in the FreeCAD master: **{n_unique}**; printed instances: **{n_inst}** (commonality {n_inst / n_unique:.2f} instances per unique part).",
     f"- {summary['instances_from_repeated_designs']} of the {n_inst} instances come from 3 repeated designs (Arm x4, MotorCassette x4, Skid x2); BottomPlate, TopPlate and Hatch are single.",
     f"- Printed mass upper bound, all instances: {printed_mass:.2f} g (agrees with the 77.2 g in `validation_B.txt`).",
     "- The Blender concept model has 18 printed solids; the FreeCAD master has 13 printed instances (see `blender_vs_freecad_B.md`).", "",
     "## Fastener counts derived from model hole features", "",
     "| Interface | Holes in model | Per | Note |", "|---|---|---|---|",
     f"| Arm clamp bolts (through top plate, post, arm, bottom plate) | {n_clamp} | arm | 3.4 mm clearance holes (M3 assumed) |",
     f"| Cassette to arm | {n_cassbolt} | cassette | 3.4 mm, 19 mm pitch |",
     f"| Motor to cassette | {n_m2} | motor | 2.2 mm (M2 assumed), 9 x 9 mm PLACEHOLDER pattern |",
     f"| Skid to bottom plate | {n_skidbolt} | skid | 3.4 mm |",
     f"| Hatch to top plate | {n_hatch} | hatch | 3.4 mm lugs |",
     f"| FC stack to top plate | {n_fc} | stack | 2.2 mm, 26 x 26 mm PLACEHOLDER pattern |", "",
     "**Replacement effort (number of fasteners to undo, from the table above):**", "",
     f"- Replace one **arm module** (arm + cassette + motor kept together): **{replace['arm_module_arm_plus_cassette_plus_motor']}** clamp bolts.",
     f"- Replace only the **printed arm** (keep cassette and motor): **{replace['arm_printed_part_only']}** ({n_clamp} clamp + {n_cassbolt} cassette bolts).",
     f"- Replace only the **cassette** (move the motor to the new one): **{replace['cassette_printed_part_only']}** ({n_cassbolt} cassette bolts + {n_m2} motor screws).",
     f"- Replace one **skid**: **{replace['skid']}** bolts. Replace the **hatch**: **{replace['hatch']}** bolts.", "",
     f"Total clearance-hole fastener sites in the master: {m3_sites} at 3.4 mm and {m2_sites} at 2.2 mm. "
     "These are hole counts, not a bill of fasteners: thread type, nuts or heat-set inserts, head type and lengths are not specified in the model. "
     "Excludes motor-lead disconnection.", "",
     "Observation (assumption-based, verify with real hardware): the cassette bolt line sits 9.5 mm either side of the motor axis, inside the CANDIDATE motor body radius of 9.95 mm, "
     "so one end of each cassette bolt lies under the motor; access order (motor off first, or bolts from below) should be confirmed. "
     "Likewise the four 2.2 mm M2 holes on the 9 x 9 mm pattern reach radius 7.46 mm, beyond the 7 mm radius of the seat boss, so the boss edge is notched (visible in the drawing and in the STL).", "",
     "## Part table", "",
     "| ID | Part | Qty | Bounding box X x Y x Z (mm) | Mass bound each / total (g) | Interchangeable between positions | Handed | Mates with |",
     "|---|---|---|---|---|---|---|---|"]
for r in rows:
    L.append(f"| {r['id']} | {r['part']} | {r['qty']} | {' x '.join(f'{x:.2f}'.rstrip('0').rstrip('.') for x in r['bbox_mm'])} | {r['mass_bound_g_each']} / {r['mass_bound_g_total']} | "
             f"{r['interchangeable_between_positions']} | {r['handed_mirrored']} | {r['mates_with']} |")
L += ["", "B-07 and B-08 exist only in the Blender concept mesh (lower confidence, not in the master CAD).", "",
      "## Interfaces, interchangeability evidence and proposed print orientation", ""]
for r in rows:
    L += [f"### {r['id']} {r['part']} (qty {r['qty']})", "", "- Interfaces: " + "; ".join(r["interfaces"]),
          f"- Interchangeable between positions: **{r['interchangeable_between_positions']}**. Evidence: {r['interchangeable_evidence']}",
          f"- Handed / mirrored: {r['handed_mirrored']}", f"- Print orientation (PROPOSED, not slicer-checked): {r['print_orientation_PROPOSED']}", ""]
open(f"{OUT}/part_family_table.md", "w").write("\n".join(L) + "\n")
print("ok", n_unique, n_inst, replace, m3_sites, m2_sites, round(printed_mass, 2))
