"""Propulsion / mass / hover-power SCREENING arithmetic for the PDR. NOT a performance prediction.
Outputs PDR/supporting/calculations/propulsion_screening.{json,md} and two dark-theme figures."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dlib import *
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
CALC = os.path.join(HERE, "..", "supporting", "calculations")
FIG = os.path.join(HERE, "..", "figures", "diagrams")
g = 9.80665

# ---- mass budget (g): (label, low, high, basis)
frame_100 = 75.12                      # Concept B printed parts at 100% infill (Blender metrics_concept_B.json)
mass = [
    ("Motors x4", 36.4, 36.4, "iFlight: 9.1 g each with leads (manufacturer claim)"),
    ("AIO board", 5.58, 5.92, "BETAFPV: 5.58 g without / 5.92 g with motor connectors"),
    ("Propellers x4", 4.72, 4.96, "RDQ 1.18 g / BETAFPV 1.24 g each"),
    ("Battery", 60.0, 64.0, "RDQ 62 g +/-2 g"),
    ("Printed frame", 0.25 * frame_100, 0.60 * frame_100, "ASSUMPTION: 25-60% effective infill of the 75 g solid bound; slicer TBD"),
    ("Fasteners + inserts", 6.0, 10.0, "ASSUMPTION (M2/M3 hardware for 18 printed parts)"),
    ("Wiring, cord, cap, straps", 6.0, 12.0, "ASSUMPTION (AIO accessories not mass-published)"),
]
m_lo = sum(x[1] for x in mass); m_hi = sum(x[2] for x in mass)

# ---- published reference table (iFlight XING2 1404 3000KV, '4030' prop, 16 V)
tab = [(50, 2.40, 186), (60, 3.13, 215), (70, 4.51, 269), (80, 6.10, 307), (90, 9.40, 362), (100, 13.80, 489)]
# ---- screening similarity scaling of the 100% point: T ~ V^2 D^4 (const KV, ignores pitch/CT change)
D_ref, D_new = 101.6, 76.49
scale_D = (D_new / D_ref) ** 4
def t_scaled(v):
    return 489 * (v / 16.0) ** 2 * scale_D

res = dict(mass_total_g=[round(m_lo, 1), round(m_hi, 1)], frame_mass_100pct_g=frame_100)
res["hover_thrust_per_motor_gf"] = [round(m_lo / 4, 1), round(m_hi / 4, 1)]
res["hover_over_lowest_published_row"] = [round(m_lo / 4 / 186, 2), round(m_hi / 4 / 186, 2)]
sc = {}
for v in (11.1, 12.6):
    t = t_scaled(v)
    sc[f"{v} V"] = dict(per_motor_gf=round(t, 1), total_gf=round(4 * t, 1),
                        twr_range=[round(4 * t / m_hi, 2), round(4 * t / m_lo, 2)])
res["screening_scaled_max_thrust"] = sc
res["scaling_factor_D4"] = round(scale_D, 4)

# ---- hover power by momentum theory
rho = 1.225; A = math.pi * (D_new / 2000) ** 2
def p_ideal(m_g):
    T = m_g / 1000 * g / 4
    return 4 * T ** 1.5 / math.sqrt(2 * rho * A)
eta_lo, eta_hi = 0.22, 0.45              # figure-of-merit x motor/ESC efficiency (assumption)
avionics_W = 1.5                          # assumption
Pe_best = p_ideal(m_lo) / eta_hi + avionics_W
Pe_worst = p_ideal(m_hi) / eta_lo + avionics_W
E_nom = 11.1 * 0.650                      # Wh
E_use = (0.70 * E_nom, 0.80 * E_nom)     # usable fraction assumption
t_best = E_use[1] / Pe_best * 60
t_worst = E_use[0] / Pe_worst * 60
res["hover_power"] = dict(ideal_W=[round(p_ideal(m_lo), 1), round(p_ideal(m_hi), 1)],
                          electrical_W=[round(Pe_best, 1), round(Pe_worst, 1)],
                          current_A_at_11p1V=[round(Pe_best / 11.1, 2), round(Pe_worst / 11.1, 2)],
                          avg_C_rate=[round(Pe_best / 11.1 / 0.65, 1), round(Pe_worst / 11.1 / 0.65, 1)],
                          battery_energy_Wh=round(E_nom, 2), usable_Wh=[round(E_use[0], 2), round(E_use[1], 2)],
                          endurance_min=[round(t_worst, 1), round(t_best, 1)],
                          energy_for_30s_hover_Wh=round(Pe_worst * 30 / 3600, 3),
                          assumptions="FoM*eta total 0.22-0.45; avionics 1.5 W; usable energy 70-80% of nominal")
res["esc_check"] = dict(motor_peak_A_published=13.8, esc_cont_A=20, esc_peak_A=25,
                        note="Published motor peak 13.8 A is on a larger prop at 16 V; below the 20 A continuous rating for one channel. 3S with a 3-inch prop expected lower but UNVERIFIED; ESC rating basis (per channel) not stated by the maker.")
res["battery_check"] = dict(label="80C x 0.65 Ah = 52 A (seller label, not evidence)", peak_demand_if_all_motors_at_13p8A_A=55.2,
                            note="Illustrative only: four motors at the published 4S/4-inch peak would exceed the label; irrelevant to 3S/3-inch operation but shows why exact-pair measurement is required.")
json.dump(res, open(os.path.join(CALC, "propulsion_screening.json"), "w"), indent=1)

# ---- Markdown
md = f"""# Propulsion, Mass and Hover-Power Screening (PDR supporting calculation)

**Date:** 2026-12-20. **Status:** screening arithmetic only. Labels: *published* = from a manufacturer/retailer page (see source register); *derived* = arithmetic on published numbers; *assumption* = chosen by the author. **Nothing here is a measured result or a performance claim; PERF-006 margins stay TBD until the exact motor + prop + battery is bench-measured.**

## 1. Mass budget (concept B, all-up, with battery)
| Item | Low [g] | High [g] | Basis |
|---|---:|---:|---|
""" + "\n".join(f"| {a} | {b:.1f} | {c:.1f} | {d} |" for a, b, c, d in mass) + f"""
| **Total** | **{m_lo:.1f}** | **{m_hi:.1f}** | sum; BOM.md planning range 137-176 g |

The frame line scales the Blender 100%-infill upper bound ({frame_100:.1f} g) by an assumed 25-60% effective infill. The simulation uses 350 g (assumed), which is 2.0-2.5x this budget (see risk R-02).

## 2. Hover thrust requirement (derived)
- Weight at {m_lo:.0f}-{m_hi:.0f} g: {m_lo/1000*g:.2f}-{m_hi/1000*g:.2f} N; per motor {m_lo/4:.0f}-{m_hi/4:.0f} gf.
- Lowest row in the published iFlight table is 186 gf (50% throttle, '4030' prop, 16 V). Hover requirement is {m_lo/4/186:.2f}-{m_hi/4/186:.2f} of that row. **Different prop and voltage, informational only.**

## 3. Maximum-thrust scaling (low confidence)
The only published data point set is 4030 prop at 16 V (100% throttle: 13.8 A, 489 gf, 221 W). To see whether the 3S/3016 pairing is plausible at all, apply similarity scaling T proportional to V^2 D^4 at constant KV (ignores pitch, blade count, loading; error could be +/-50% or more):

| Supply | Scaled max thrust per motor | Four motors | Thrust/weight over {m_lo:.0f}-{m_hi:.0f} g |
|---|---:|---:|---:|
| 11.1 V | {sc['11.1 V']['per_motor_gf']} gf | {sc['11.1 V']['total_gf']} gf | {sc['11.1 V']['twr_range'][0]}-{sc['11.1 V']['twr_range'][1]} |
| 12.6 V | {sc['12.6 V']['per_motor_gf']} gf | {sc['12.6 V']['total_gf']} gf | {sc['12.6 V']['twr_range'][0]}-{sc['12.6 V']['twr_range'][1]} |

Reading: hover is feasible on this arithmetic but thrust-to-weight could be near or below the usual ~2:1 control-authority rule of thumb. This is why an exact-pair static thrust/current/temperature test is a gate before flight. D ratio factor (76.49/101.6)^4 = {scale_D:.3f}.

## 4. Hover electrical power and endurance (momentum theory, assumptions stated)
- Disc area per rotor A = pi (0.03825 m)^2 = {A*1e4:.2f} cm^2; ideal hover power P = sum T^1.5 / sqrt(2 rho A) with rho = 1.225 kg/m^3.
- Ideal: {res['hover_power']['ideal_W'][0]}-{res['hover_power']['ideal_W'][1]} W. With figure-of-merit x motor/ESC efficiency 0.22-0.45 and 1.5 W avionics: {res['hover_power']['electrical_W'][0]}-{res['hover_power']['electrical_W'][1]} W, i.e. {res['hover_power']['current_A_at_11p1V'][0]}-{res['hover_power']['current_A_at_11p1V'][1]} A at 11.1 V ({res['hover_power']['avg_C_rate'][0]}-{res['hover_power']['avg_C_rate'][1]} C on a 650 mAh pack).
- Battery energy {E_nom:.2f} Wh nominal, 70-80% usable: {res['hover_power']['usable_Wh'][0]}-{res['hover_power']['usable_Wh'][1]} Wh -> endurance **{res['hover_power']['endurance_min'][0]}-{res['hover_power']['endurance_min'][1]} min** screening range. PERF-001 needs 30 s (about {res['hover_power']['energy_for_30s_hover_Wh']} Wh), so energy margin is large on this arithmetic. Real packs sag; real props are less efficient than momentum theory. Treat as an order-of-magnitude figure only.

## 5. Electrical compatibility checks
| Check | Result | Basis |
|---|---|---|
| Motor voltage class vs pack | XING2 listed 3-4S; pack 3S | published |
| ESC current vs published motor peak | 13.8 A (4-inch, 16 V) < 20 A continuous / 25 A peak | published; applies to one channel only if the rating is per-channel (not stated) |
| Pack C-rating | '80C' x 0.65 Ah = 52 A is a seller label, not continuous-current evidence | listing |
| AIO max voltage | only '2-3S' stated; 12.6 V fully charged not numerically confirmed | published gap |
| Prop retention | 5.5 mm hub on a 1.5 mm shaft with 4 mm protrusion; method unpublished | UNVERIFIED |
| Matched 3S / 3-inch thrust, current, temperature | none published | UNVERIFIED |

Script: PDR/scripts/calc_propulsion.py (re-run to regenerate).
"""
open(os.path.join(CALC, "propulsion_screening.md"), "w").write(md)

# ---- Figure 08: mass budget (stacked bar low/high)
fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=BG)
ax = fig.add_axes([0.07, 0.14, 0.52, 0.76], facecolor=PANEL)
cols = [CYAN, "#2aa3b3", GREEN, AMBER, "#8f7bd1", "#c9ced6", MUTED]
labels = [m[0] for m in mass]
for j, name in enumerate(["Low", "High"]):
    bottom = 0
    for i, m in enumerate(mass):
        v = m[1] if j == 0 else m[2]
        ax.bar(j, v, bottom=bottom, color=cols[i], width=0.55, edgecolor=BG, label=labels[i] if j == 0 else None)
        if v > 7:
            ax.text(j, bottom + v / 2, f"{v:.0f} g", ha="center", va="center", color=BG, fontsize=12, fontweight="bold")
        bottom += v
    ax.text(j, bottom + 3, f"{bottom:.0f} g", ha="center", color=TXT, fontsize=16, fontweight="bold")
ax.set_xticks([0, 1]); ax.set_xticklabels(["Low estimate", "High estimate"], color=TXT, fontsize=13)
ax.set_ylim(0, 215); ax.tick_params(colors=MUTED); ax.set_ylabel("Mass [g]", color=MUTED, fontsize=13)
ax.set_ylim(0, 215)
for s in ax.spines.values(): s.set_color(LINE)
ax.grid(axis="y", color=LINE, lw=0.8); ax.set_axisbelow(True)
ax.legend(loc="upper left", facecolor=PANEL2, edgecolor=LINE, labelcolor=TXT, fontsize=11, framealpha=1)
fig.text(0.07, 0.94, "All-up mass budget, Concept B with battery", color=TXT, fontsize=18, fontweight="bold")
fig.text(0.07, 0.905, f"Simulation currently assumes 350 g (off scale). Budget {m_lo:.0f}-{m_hi:.0f} g from published masses plus labelled assumptions.", color=MUTED, fontsize=12)
ax2 = fig.add_axes([0.66, 0.14, 0.30, 0.76], facecolor=PANEL)
ax2.set_xlim(0, 1); ax2.set_ylim(0, 1); ax2.axis("off")
lines = [("Hover thrust per motor", f"{m_lo/4:.0f}-{m_hi/4:.0f} gf", CYAN),
         ("Lowest published row", "186 gf (4030 prop, 16 V)", MUTED),
         ("Scaled max T/W, 11.1-12.6 V", f"{sc['11.1 V']['twr_range'][0]}-{sc['12.6 V']['twr_range'][1]} (low confidence)", AMBER),
         ("Hover power (screening)", f"{res['hover_power']['electrical_W'][0]:.0f}-{res['hover_power']['electrical_W'][1]:.0f} W", CYAN),
         ("Hover current at 11.1 V", f"{res['hover_power']['current_A_at_11p1V'][0]:.1f}-{res['hover_power']['current_A_at_11p1V'][1]:.1f} A", CYAN),
         ("Endurance (screening)", f"{res['hover_power']['endurance_min'][0]:.0f}-{res['hover_power']['endurance_min'][1]:.0f} min", GREEN),
         ("PERF-001 energy need", f"~{res['hover_power']['energy_for_30s_hover_Wh']:.2f} Wh for 30 s", GREEN)]
y = 0.93
for a, b, c in lines:
    ax2.text(0.02, y, a, color=MUTED, fontsize=12, va="top"); ax2.text(0.02, y - 0.045, b, color=c, fontsize=15, fontweight="bold", va="top"); y -= 0.125
ax2.text(0.02, 0.04, "DERIVED SCREENING ARITHMETIC.\nNot measured. Bench test is the gate.", color=AMBER, fontsize=11, va="bottom")
fig.savefig(os.path.join(FIG, "08_mass_budget_screening.png"), dpi=120, facecolor=BG)
plt.close(fig)
print(json.dumps(res, indent=1)[:1500])
