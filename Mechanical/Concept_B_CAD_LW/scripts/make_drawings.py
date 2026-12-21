"""Part and overall drawings for Concept B CAD (dark 1920x1080 PNG + white A3 PDF). Primitives from drawlib.py (copied from
PDR/scripts/drawings, original untouched). Every dimension value is measured from the FreeCAD BRep projections
(docs/drawing_data.json) or read from the Params that drive the model (docs/params_evaluated.json); nothing is typed in.
Cyan dimension = SPEC / derived / published; amber = depends on a PLACEHOLDER / CANDIDATE / ASSUMPTION parameter.
usage: python make_drawings.py"""
import json, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import *
from matplotlib.backends.backend_pdf import PdfPages
import cb_params

ROOT = os.environ.get("CB_ROOT", "/Users/warrenschindler/Documents/PP_drone/PP_drone/Mechanical/Concept_B_CAD")
D = json.load(open(ROOT + "/docs/drawing_data.json"))
P = json.load(open(ROOT + "/docs/params_evaluated.json"))
NOTE = {a: n for a, v, u, n in cb_params.PARAMS}
UNIT = {a: u for a, v, u, n in cb_params.PARAMS}
RHO = 1.24
OUT = ROOT + "/drawings"
os.makedirs(OUT, exist_ok=True)
UNV = ("PLACEHOLDER", "CANDIDATE", "ASSUMPTION")

def col_of(aliases):
    for a in aliases:
        if any(u in NOTE.get(a, "") for u in UNV):
            return "amber"
    return "cyan"

PARTS = [
 ("CB01_BottomPlate", "CB-01", "BOTTOM PLATE", 1, ["plate_L", "plate_W", "plate_t", "plate_chamf", "boss_od", "arm_t", "boss_x", "boss_y", "clamp_r1", "clamp_r2", "tray_post_x", "tray_post_y", "m3_clear_d", "lead_win_L", "lead_win_W", "pocket_depth_proud", "m3_nut_af", "nut_clear"]),
 ("CB02_TopPlate", "CB-02", "TOP PLATE", 1, ["plate_L", "plate_W", "plate_t", "fc_pattern", "fc_post_d", "fc_post_h", "fc_window", "hatch_lug_x", "tray_access_d", "boss_x", "boss_y", "m2_clear_d", "m2_nut_af"]),
 ("CB03_Hatch", "CB-03", "FC HATCH (ENCLOSURE)", 1, ["hatch_half", "hatch_h", "hatch_wall", "hatch_chamf", "hatch_cav_chamf", "fc_clear", "fc_outline", "fc_stack_h", "lug_t", "lug_w", "hatch_lug_x", "sens_pad", "sens_pad_h", "sens_pattern", "ant_d"]),
 ("CB04_Arm", "CB-04", "ARM", 4, ["arm_L", "arm_r0", "arm_u_end", "arm_w", "arm_t", "clamp_r1", "clamp_r2", "motor_r", "cass_bolt_sp", "groove_w", "groove_d", "groove_y", "bore_d", "tie_L", "tie_W"]),
 ("CB05_MotorCassette", "CB-05", "MOTOR CASSETTE", 4, ["cass_L", "cass_W", "cass_t", "boss_d", "boss_h", "bore_d", "motor_pattern", "m2_clear_d", "m2_cb_d", "m2_cb_depth", "cass_bolt_sp", "m3_clear_d"]),
 ("CB06_ArmClampPlate", "CB-06", "ARM CLAMP / REINFORCEMENT PLATE", 4, ["clamp_plate_L", "clamp_plate_W", "clamp_plate_t", "clamp_pitch", "m3_clear_d"]),
 ("CB07_LandingStrut", "CB-07", "LANDING STRUT", 4, ["strut_H", "flange_in", "flange_out", "flange_W", "flange_t", "strut_leg_t", "strut_leg_w", "leg_top_x", "strut_run", "foot_L", "foot_t", "clamp_pitch"]),
 ("CB08_Skid", "CB-08", "SKID", 2, ["skid_L", "skid_w", "skid_t", "skid_foot_x", "m3_head_d", "m3_head_k"]),
 ("CB09_BatteryTray", "CB-09", "BATTERY TRAY (UNDERSLUNG)", 1, ["tray_in_L", "tray_in_W", "tray_wall", "tray_floor_t", "tray_wall_h", "tray_H", "tray_post_x", "tray_post_y", "tray_post_d", "strap_w", "strap_slot_t", "strap_x", "tray_lead_w", "battery_L", "battery_W", "battery_H"]),
]
DISC = "CONCEPT GEOMETRY - NOT RELEASED - NO TOLERANCES - amber = PLACEHOLDER / CANDIDATE / ASSUMPTION dependent"
manifest = []

def ext(views):
    pts = [p for l in views["vis"] for p in l]
    a = np.array(pts)
    return a.min(0), a.max(0)

def frame(S, pid, title, sub, qty=None, mass=None, sheet=""):
    W, H, k, fs = S.W, S.H, S.k, S.fs
    hh = 0.058 * H
    S.rect(0, H - hh, W, hh, fc="panel", ec="grid", lw=0.8, z=1)
    S.text(0.014 * W, H - hh / 2, f"{pid}   {title}", size=fs * 1.55, weight="bold")
    S.text(0.014 * W + S.tw(f"{pid}   {title}", fs * 1.55, "bold") + 26 * k, H - hh / 2, sub, c="muted", size=fs * 0.95)
    S.chip(W - 0.014 * W, H - hh / 2, "SOURCE: FreeCAD part files (Params + BRep, TechDraw HLR)", c="green", size=fs * 0.9, ha="right")
    x0, x1, y0, th = 0.012 * W, W - 0.012 * W, 0.012 * H, 0.09 * H
    S.rect(x0, y0, x1 - x0, th, fc="panel", ec="line", lw=1.0, z=1)
    cells = [("TITLE", title, 0.30), ("PART ID", pid, 0.08), ("QTY", "-" if qty is None else str(qty), 0.05), ("MATERIAL", "PLA (assumed)", 0.09),
             ("MASS UPPER BOUND", "-" if mass is None else f"{mass:.2f} g (V x 1.24 g/cm3, 100% infill)", 0.24), ("UNITS / PROJ.", "mm, third angle", 0.10), ("SHEET", sheet, 0.14)]
    x = x0
    for lab, val, f in cells:
        w = f * (x1 - x0)
        S.line((x, y0), (x, y0 + th), c="line", lw=0.6)
        S.text(x + 6 * k, y0 + th - 12 * k, lab, c="muted", size=fs * 0.72)
        S.text(x + 6 * k, y0 + th * 0.36, val, size=fs * 0.95, weight="bold")
        x += w
    S.text(x0 + 6 * k, y0 + th + 11 * k, DISC, c="amber", size=fs * 0.78)

def put_table(S, x, ytop, wpx, title, rows, fsz=None):
    """rows: (label, value_text, color)"""
    k, fs = S.k, (fsz or S.fs * 0.82)
    S.text(x, ytop, title, c="muted", size=fs * 0.95, weight="bold")
    y = ytop - 19 * k
    for lab, val, c in rows:
        S.text(x, y, lab, size=fs)
        S.text(x + wpx, y, val, c=c, size=fs, ha="right", weight="bold")
        S.line((x, y - 8 * k), (x + wpx, y - 8 * k), c="grid", lw=0.4)
        y -= 17 * k
    return y

def hole_groups(part):
    g = {}
    for h in part["holes"]:
        if h["concave"] and h["full"] and abs(h["axis"][2]) > 0.99:
            g.setdefault(round(h["dia"], 2), []).append((round(h["cx"], 2), round(h["cy"], 2), h["z0"], h["z1"]))
    # de-duplicate stacked faces (same x,y,dia)
    for d in g:
        seen = {}
        for (x, y, z0, z1) in g[d]:
            kk = (x, y)
            if kk in seen:
                seen[kk] = (x, y, min(seen[kk][2], z0), max(seen[kk][3], z1))
            else:
                seen[kk] = (x, y, z0, z1)
        g[d] = list(seen.values())
    return g

def part_sheet(theme, spec, sheet_no, n_sheets):
    name, pid, title, qty, aliases = spec
    T = DARK if theme == "dark" else LIGHT
    W, H = (1920, 1080) if theme == "dark" else (1654, 1169)
    S = Sheet(T, W, H); k = S.k; fs = S.fs
    part = D["parts"][name]
    mass = part["volume"] * RHO / 1000.0
    frame(S, pid, title, "PP Drone Concept B CAD | part-local frame | third-angle | mm", qty, mass, f"{sheet_no} / {n_sheets}")
    vw = part["views"]
    (tx0, ty0), (tx1, ty1) = ext(vw["top"])
    (fx0, fz0), (fx1, fz1) = ext(vw["front"])
    (rx0, rz0), (rx1, rz1) = ext(vw["right"])
    bx, by, bz = tx1 - tx0, ty1 - ty0, fz1 - fz0
    cT = (0.02 * W, 0.47 * H, 0.50 * W, 0.925 * H)
    cF = (0.02 * W, 0.155 * H, 0.50 * W, 0.45 * H)
    cR = (0.52 * W, 0.47 * H, 0.70 * W, 0.925 * H)
    cI = (0.52 * W, 0.155 * H, 0.70 * W, 0.45 * H)
    padX, padY = 120 * k, 95 * k
    s = min((cT[2] - cT[0] - padX - 170 * k) / bx, (cT[3] - cT[1] - padY) / by,
            (cF[3] - cF[1] - padY) / bz, (cR[2] - cR[0] - padX) / by, (cR[3] - cR[1] - padY) / bz) * 0.95
    s = max(min(s, 14.0 * k), 1e-3)
    # snap scale to a round number for the title block
    VT = View(S, vw["top"], cT, s, "top", pad=(70 * k, 170 * k, 40 * k, 60 * k))
    VF = View(S, vw["front"], cF, s, "front", pad=(70 * k, 20 * k, 70 * k, 15 * k))
    VR = View(S, vw["right"], cR, s, "right", pad=(20 * k, 20 * k, 70 * k, 20 * k))
    # align front view horizontally with top view
    VF.ox = VT.ox + 0.0
    for v in (VT, VF, VR):
        v.draw()
    # iso
    (ix0, iy0), (ix1, iy1) = ext(vw["iso"])
    si = min((cI[2] - cI[0] - 30 * k) / (ix1 - ix0), (cI[3] - cI[1] - 30 * k) / (iy1 - iy0)) * 0.9
    VI = View(S, vw["iso"], cI, si, "iso", hid=False)
    VI.draw(iso=True)
    S.text((cI[0] + cI[2]) / 2, cI[3] - 4 * k, "ISOMETRIC (not to scale)", c="muted", size=fs * 0.8, ha="center")
    S.text(VT.L(), VT.Tp() + 52 * k, "TOP", c="muted", size=fs * 0.85, weight="bold")
    S.text(VF.L(), VF.Tp() + 14 * k, "FRONT", c="muted", size=fs * 0.85, weight="bold")
    S.text(VR.L(), VR.Tp() + 14 * k, "RIGHT", c="muted", size=fs * 0.85, weight="bold")
    S.text(cF[0] + 4 * k, cF[1] + 2 * k, f"SCALE {s / k * 1.0:.2f} : 1 (px-mm basis, sheet-relative; check dimensions, not the scale)" if False else "", c="muted")
    # overall dims (measured from projections)
    ccolor = col_of(aliases[:4])
    rows_dim = []
    VT.hdim(tx0, tx1, ty1, ty1, VT.Tp() + 34 * k, fmt(bx), "cyan")
    VT.vdim(ty0, ty1, tx1, tx1, VT.R() + 34 * k, fmt(by), "cyan")
    VF.vdim(fz0, fz1, fx0, fx0, VF.L() - 34 * k, fmt(bz), "cyan")
    VR.hdim(rx0, rx1, rz0, rz0, VR.B() - 34 * k, fmt(rx1 - rx0), "cyan")
    manifest.append(dict(sheet=pid, kind="overall", x_mm=round(bx, 3), y_mm=round(by, 3), z_mm=round(bz, 3), source="BRep bounding box via HLR projection"))
    # hole callouts + pitch dims (top view)
    G = hole_groups(part)
    order = sorted(G.items(), key=lambda kv: -len(kv[1]))
    tab = []
    ytxt = VT.Tp() - 18 * k
    for gi, (dia, lst) in enumerate(order):
        c = "amber" if any(dia == round(P.get(a, -1), 2) for a in ("m2_clear_d", "fc_hole_d", "motor_m2_d", "m2_cb_d", "sens_pilot_d", "bore_d", "ant_d", "groove_w")) else "cyan"
        if dia in (round(P["m2_clear_d"], 2), round(P["m3_clear_d"], 2)):
            c = "amber"      # clearance diameters are ASSUMPTIONs
        zr = f"z {min(l[2] for l in lst):.1f}..{max(l[3] for l in lst):.1f}"
        pts = ", ".join(f"({x:.1f},{y:.1f})" for x, y, _, _ in sorted(lst)[:4]) + (" ..." if len(lst) > 4 else "")
        tab.append((f"{len(lst)}x  D{dia:g}", zr, c))
        if gi < 4:
            ref = sorted(lst, key=lambda l: (-l[0], -l[1]))[0]
            VT.leader((ref[0], ref[1]), (VT.R() + 24 * k, ytxt - gi * 40 * k), f"{len(lst)}x D{dia:g}", c)
        manifest.append(dict(sheet=pid, kind="hole_group", dia=dia, count=len(lst), positions=sorted(lst)))
    # pitch dims for the largest group
    if order:
        dia, lst = order[0]
        xs = sorted(set(round(l[0], 2) for l in lst)); ys = sorted(set(round(l[1], 2) for l in lst))
        c0 = "amber" if dia in (round(P["m2_clear_d"], 2), round(P["m3_clear_d"], 2)) else "cyan"
        if len(xs) > 1:
            VT.hdim(xs[0], xs[-1], ty0, ty0, VT.B() - 24 * k, fmt(xs[-1] - xs[0]), c0)
        if len(ys) > 1:
            VT.vdim(ys[0], ys[-1], tx0, tx0, VT.L() - 26 * k, fmt(ys[-1] - ys[0]), c0)
    # right panel: critical dimension schedule (values from Params) + hole table
    px = 0.72 * W; pw = 0.265 * W
    rows = []
    for a in aliases:
        if a not in P:
            continue
        c = col_of([a]) if True else "cyan"
        rows.append((a, f"{P[a]:.3f}".rstrip("0").rstrip(".") + " " + UNIT.get(a, "mm"), c))
        manifest.append(dict(sheet=pid, kind="param", alias=a, value=round(P[a], 4), unit=UNIT.get(a, "mm"), status="amber" if c == "amber" else "cyan", note=NOTE.get(a, "")))
    y = put_table(S, px, 0.915 * H, pw, "CRITICAL DIMENSIONS (Params-driven)", rows)
    y = put_table(S, px, y - 14 * k, pw, "HOLES (cylindrical, axis // Z)", tab[:10]) if tab else y
    feat = [f for f in part["features"] if "nut" in f.lower() or "Pocket" in f or "Pad" in f]
    S.text(px, y - 16 * k, "FEATURES (PartDesign tree)", c="muted", size=fs * 0.82, weight="bold")
    yy = y - 34 * k
    for f in part["features"]:
        if yy < 0.16 * H:
            break
        S.text(px, yy, f, c="line", size=fs * 0.70)
        yy -= 13.5 * k
    # legend
    S.text(0.02 * W, 0.935 * H - 0.058 * H + 6 * k, "", c="muted")
    S.ax.plot([0.52 * W], [0.138 * H], "s", color=S.col("cyan"), ms=5 * k)
    S.text(0.525 * W, 0.138 * H, "SPEC / derived / published", c="cyan", size=fs * 0.78)
    S.ax.plot([0.63 * W], [0.138 * H], "s", color=S.col("amber"), ms=5 * k)
    S.text(0.635 * W, 0.138 * H, "PLACEHOLDER / CANDIDATE / ASSUMPTION", c="amber", size=fs * 0.78)
    return S

def overall_sheet(theme, sheet_no, n_sheets):
    T = DARK if theme == "dark" else LIGHT
    W, H = (1920, 1080) if theme == "dark" else (1654, 1169)
    S = Sheet(T, W, H); k = S.k; fs = S.fs
    asm = D["assembly"]
    frame(S, "CB-00", "OVERALL ASSEMBLY (assembled state)", "PP Drone Concept B CAD | global frame X fwd, Y left, Z up | third-angle | mm", None, None, f"{sheet_no} / {n_sheets}")
    vw = asm["views"]
    (tx0, ty0), (tx1, ty1) = ext(vw["top"]); (fx0, fz0), (fx1, fz1) = ext(vw["front"]); (rx0, rz0), (rx1, rz1) = ext(vw["right"])
    cT = (0.02 * W, 0.50 * H, 0.52 * W, 0.86 * H); cF = (0.02 * W, 0.155 * H, 0.38 * W, 0.50 * H)
    cR = (0.40 * W, 0.155 * H, 0.72 * W, 0.50 * H); cI = (0.54 * W, 0.50 * H, 0.72 * W, 0.925 * H)
    s = min((cT[2] - cT[0] - 190 * k) / (tx1 - tx0), (cT[3] - cT[1] - 120 * k) / (ty1 - ty0), (cF[3] - cF[1] - 95 * k) / (fz1 - fz0), (cR[2] - cR[0] - 150 * k) / (rx1 - rx0), (cF[2] - cF[0] - 190 * k) / (fx1 - fx0)) * 0.97
    VT = View(S, vw["top"], cT, s, "top", hid=False, pad=(60 * k, 130 * k, 50 * k, 70 * k))
    VF = View(S, vw["front"], cF, s, "front", hid=False, pad=(60 * k, 130 * k, 60 * k, 20 * k)); VF.ox = VT.ox
    VR = View(S, vw["right"], cR, s, "right", hid=False, pad=(40 * k, 40 * k, 60 * k, 20 * k))
    for v in (VT, VF, VR):
        v.draw()
    (ix0, iy0), (ix1, iy1) = ext(vw["iso"])
    si = min((cI[2] - cI[0] - 30 * k) / (ix1 - ix0), (cI[3] - cI[1] - 30 * k) / (iy1 - iy0)) * 0.92
    VI = View(S, vw["iso"], cI, si, "iso", hid=False); VI.draw(iso=True)
    S.text(VT.L(), VT.Tp() + 52 * k, "TOP", c="muted", size=fs * 0.85, weight="bold"); S.text(VF.L(), VF.Tp() + 14 * k, "FRONT", c="muted", size=fs * 0.85, weight="bold")
    S.text(VR.L(), VR.Tp() + 14 * k, "RIGHT", c="muted", size=fs * 0.85, weight="bold")
    mxy = P["motor_xy"]; sp = P["motor_spacing"]; dg = P["motor_diag"]
    # top-view dimensions
    VT.hdim(-mxy, mxy, mxy, mxy, VT.Tp() + 38 * k, f"{fmt(sp)}", "cyan")
    VT.hdim(tx0, tx1, ty1, ty1, VT.Tp() + 76 * k, f"{fmt(tx1 - tx0)}", "amber")
    VT.vdim(-mxy, mxy, mxy, mxy, VT.R() + 34 * k, f"{fmt(sp)}", "cyan")
    VT.vdim(ty0, ty1, tx1, tx1, VT.R() + 76 * k, f"{fmt(ty1 - ty0)}", "amber")
    VT.adim((-mxy, -mxy), (mxy, mxy), 40, f"{fmt(dg)}", "cyan")
    VT.hdim(-P["plate_L"] / 2, P["plate_L"] / 2, -P["plate_W"] / 2, -P["plate_W"] / 2, VT.B() - 28 * k, f"{fmt(P['plate_L'])}", "cyan")
    VT.vdim(-P["plate_W"] / 2, P["plate_W"] / 2, -P["plate_L"] / 2, -P["plate_L"] / 2, VT.L() - 26 * k, f"{fmt(P['plate_W'])}", "cyan")
    # front-view dims (z levels)
    zg, zt = fz0, fz1
    VF.vdim(zg, zt, fx0, fx0, VF.L() - 30 * k, f"{fmt(zt - zg)}", "cyan")
    zprop = P["z_prop"] + P["prop_seat"] + P["prop_hub_t"] / 2
    VF.vdim(zg, zprop, fx1, fx1, VF.R() + 30 * k, f"{fmt(zprop - zg)}", "amber")
    VF.vdim(zg, P["z_tray_bot"], fx1, fx1, VF.R() + 78 * k, f"{fmt(P['z_tray_bot'] - zg)}", "cyan")
    VR.hdim(-P["skid_y"], P["skid_y"], zg, zg, VR.B() - 30 * k, f"{fmt(2 * P['skid_y'])}", "cyan")
    VR.vdim(zg, 0.0, rx1, rx1, VR.R() + 30 * k, f"{fmt(-zg)}", "cyan")
    manifest.append(dict(sheet="CB-00", kind="assembly", span_x=round(tx1 - tx0, 3), span_y=round(ty1 - ty0, 3), z_min=round(zg, 3), z_max=round(zt, 3), prop_plane_z=round(zprop, 3)))
    rows = [("motor spacing (adjacent)", f"{sp:.2f} mm", "cyan"), ("motor diagonal", f"{dg:.2f} mm", "cyan"), ("plate L x W x t", f"{P['plate_L']:g} x {P['plate_W']:g} x {P['plate_t']:g} mm", "cyan"),
            ("arm L / W / t", f"{P['arm_L']:.2f} / {P['arm_w']:g} / {P['arm_t']:g} mm", "cyan"), ("prop disc (swept)", f"{P['prop_d']:g} mm", "amber"),
            ("hatch outer (square)", f"{2 * P['hatch_half']:g} mm", "amber"), ("battery bay (tray in)", f"{P['tray_in_L']:g} x {P['tray_in_W']:g} mm", "amber"),
            ("gear height", f"{-P['z_ground']-0:.2f} mm below z=0", "cyan"), ("skid span", f"{2 * P['skid_y']:.2f} mm", "cyan")]
    y = put_table(S, 0.745 * W, 0.915 * H, 0.24 * W, "KEY MASTER PARAMETERS", rows)
    ins = json.load(open(ROOT + "/docs/inspection.json")); mc = ins["mass_cg"]
    rows2 = [("total (excl. wires, fasteners)", f"{mc['total_g_excluding_fasteners_wires']:.1f} g", "amber"), ("printed, 100% infill bound", f"{mc['printed_total_upper_bound_g']:.1f} g", "amber"),
             ("CG x, y, z", f"{mc['cg_mm'][0]:.1f}, {mc['cg_mm'][1]:.1f}, {mc['cg_mm'][2]:.1f} mm", "amber"), ("rotor plane z", f"{mc['rotor_plane_z']:.1f} mm", "amber")]
    y = put_table(S, 0.745 * W, y - 16 * k, 0.24 * W, "MASS / CG ESTIMATE (preliminary)", rows2)
    S.text(0.745 * W, y - 4 * k, "Dims: top = spacing, diagonal, prop span; front = height, ground-to-prop, tray clr.", c="muted", size=fs * 0.68)
    y -= 30 * k
    S.text(0.745 * W, y - 18 * k, "Props are swept-envelope discs (thin); motors, props, battery, AIO,", c="muted", size=fs * 0.75)
    S.text(0.745 * W, y - 33 * k, "XT30, capacitor are placeholders. Not analysed; not released.", c="muted", size=fs * 0.75)
    S.ax.plot([0.54 * W], [0.138 * H], "s", color=S.col("cyan"), ms=5 * k); S.text(0.545 * W, 0.138 * H, "SPEC / derived", c="cyan", size=fs * 0.78)
    S.ax.plot([0.63 * W], [0.138 * H], "s", color=S.col("amber"), ms=5 * k); S.text(0.635 * W, 0.138 * H, "PLACEHOLDER / CANDIDATE / ASSUMPTION", c="amber", size=fs * 0.78)
    return S

if __name__ == "__main__":
    n = len(PARTS) + 1
    pdf_all = PdfPages(OUT + "/ConceptB_CAD_Drawings_A3.pdf")
    sheets = [("CB-00_Overall_Assembly", None)] + [(f"{p[1]}_{p[0].split('_',1)[1]}", p) for p in PARTS]
    for i, (fname, spec) in enumerate(sheets, 1):
        for theme in ("dark", "light"):
            S = overall_sheet(theme, i, n) if spec is None else part_sheet(theme, spec, i, n)
            if theme == "dark":
                S.save_png(f"{OUT}/{fname}_dark_1920x1080.png")
            else:
                pdf_all.savefig(S.fig, facecolor=S.T["bg"])
                S.fig.savefig(f"{OUT}/{fname}_A3_white.pdf", facecolor=S.T["bg"])
                plt.close(S.fig)
        print("sheet", fname)
    pdf_all.close()
    json.dump(manifest, open(ROOT + "/docs/drawing_manifest.json", "w"), indent=1)
    print("drawings done")
