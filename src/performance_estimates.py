"""Theoretical acceleration and top-speed screening estimates (not validated). SI units."""
import json, math
g, rho = 9.80665, 1.225
masses = {"A: 25% infill, light hardware": 0.140, "B: 40% infill, Al/nylon fasteners": 0.162, "C: 100% infill": 0.207}
thrust_gf = {"(a) 302 gf total (scaled V^2 D^4)": 302.4, "(b) 540 gf total (3016 reference table, nominal)": 540.0}
CdA = {"low 0.010": 0.010, "nom 0.020": 0.020, "high 0.030": 0.030}
rows = []
for mn, m in masses.items():
    for tn, T_gf in thrust_gf.items():
        T = T_gf * 1e-3 * g; W = m * g; r = T / W
        az = (T - W) / m
        th = math.degrees(math.acos(min(1, W / T))) if r > 1 else 0
        ax = g * math.sqrt(max(r * r - 1, 0))
        v = {k: math.sqrt(2 * m * ax / (rho * c)) for k, c in CdA.items()}
        rows.append(dict(mass_case=mn, mass_kg=m, thrust_case=tn, thrust_N=round(T, 3), TW=round(r, 2), climb_acc_mps2=round(az, 2), climb_acc_g=round(az / g, 2),
                         max_tilt_deg=round(th, 1), horiz_acc_mps2=round(ax, 2), horiz_acc_g=round(ax / g, 2),
                         vmax_mps={k: round(x, 1) for k, x in v.items()}, vmax_kmh={k: round(x * 3.6) for k, x in v.items()}))
json.dump(rows, open("data/performance_estimates_2026-12-21.json", "w"), indent=1)
for r in rows: print(r["mass_case"][:2], r["thrust_case"][:3], r["TW"], r["climb_acc_mps2"], r["max_tilt_deg"], r["horiz_acc_mps2"], r["vmax_mps"])
