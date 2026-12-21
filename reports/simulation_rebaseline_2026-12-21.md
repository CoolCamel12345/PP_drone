# Simulation re-baseline to Concept_B_CAD_LW mass, inertia and estimated propulsion (R-02)

**Date:** 2026-12-21. **Status:** proposed analysis. **Simulation only: internal consistency of an assumed model; not validated, not aircraft evidence.** The old baseline and its raw data (`reports/scenarios/`, `default_config.m`) are untouched.

## 1. How the new configuration was built
| Quantity | Source | Class |
|---|---|---|
| Printed mass at 100 % infill | FreeCAD import of `CAD/Concept_B_Lightweight/PPDrone_ConceptB_Assembly.step`, 20 printed solids, 1.24 g/cm^3: **75.26 g** (matches the lead's 75.3 g bound) | derived from CAD; density assumed |
| Infill 25/40 % | uniform scale of the printed mass | ASSUMPTION; 1.2 to 2.4 mm walls print mostly as perimeters, so 25 to 40 % is likely optimistic. No slicer installed here, so no filament estimate. |
| Motors 9.1 g x4, AIO 5.58 g (5.92 with connectors), battery 62 g, props 1.18 g x4 | BOM.md / manufacturers | manufacturer claims, not re-verified |
| Fasteners | CAD solid volumes: 76 solids, 5,545 mm^3. **In steel (7.85 g/cm^3) this is 43.5 g; in nylon 6.3 g.** BOM.md allows 10 to 20 g for fasteners + wiring combined | CAD volume x assumed density |
| Wiring, cap, XT30, strap | 6 to 12 g lumped (PDR assumption); the 62 g pack figure is assumed to include its lead | ASSUMPTION |
| Inertia | per-solid FreeCAD inertia (about each CoM, verified by a box test) rescaled to the assigned mass, parallel-axis summed; props as point masses at the hub (position assumed); CAD +X taken as forward | derived; off-diagonal terms about 1e-8 kg m^2 or less, ignored |
| Arm length | CAD motor centres (+/-46.7 mm) give 66.04 mm (old sim 64 mm; BOM said 128 mm diagonal) | CAD |
| Propulsion | 4 ESTIMATED tables, see `reports/propulsion_margin_2026-12-21.md`; the 1606/4S table is no longer used | ESTIMATE, not data |
| Hover feed-forward | recomputed from the new mass and table (default_config computes it from 350 g and the 4S table) | |

Files: `src/rebaseline_mass_inertia.py`, `src/make_propulsion_estimates.py`, `Simulation/MATLAB/+ppdr/config_lw_rebaseline.m`, `Simulation/MATLAB/rebaseline_lw_run.m`, `rebaseline_lw_bigkick.m`, tables `Simulation/MATLAB/data/propulsion_estimate_*_ESTIMATE_NOT_DATA.csv`, results `data/rebaseline_2026-12-21/{cad_solids_raw.json, mass_inertia_scenarios.json, rebaseline_results.csv, rebaseline_bigkick.csv}`.

## 2. Mass, CG and inertia scenarios (all-up with battery)
| Scenario | m [g] | Ixx / Iyy / Izz [1e-4 kg m^2] | CG z vs frame origin [mm] |
|---|---:|---|---:|
| A 25 % infill, 6 g hw (optimistic) | 139.5 | 1.67 / 1.88 / 2.55 | -1.4 |
| B 40 % infill, 8 g hw (nominal) | 155.8 | 1.81 / 2.04 / 2.80 | -1.4 |
| C 100 % infill, 8 g hw | 201.0 | 2.27 / 2.57 / 3.64 | -1.1 |
| D 100 %, nylon hardware as modelled | 199.6 | 2.26 / 2.55 / 3.61 | -1.1 |
| E 100 %, steel hardware as modelled, 12 g wiring (pessimistic) | 239.8 | 2.64 / 3.03 / 4.42 | -0.4 |
| F 40 %, steel hardware as modelled | 191.3 | 2.17 / 2.49 / 3.58 | -0.4 |
Old baseline: 350 g, 5.0 / 5.0 / 8.0 e-4 kg m^2, arm 64 mm. New mass is 40 to 69 % of the old; inertia 33 to 88 % of the old.
**Finding (needs lead decision): the CAD fastener set is the single largest hidden mass.** 26+ M3 nuts and ~60 screws in steel add about 43 g, far more than the 6 to 10 g in the PDR budget (137 to 178 g). With steel hardware the aircraft is 190 to 240 g, outside the PDR range. Options: nylon/aluminium (nylon not for primary loads), heat-set inserts instead of nuts, fewer fasteners. The CAD CG lies about 33 mm below the rotor plane; the sim applies thrust at the CG plane (a simplification that ignores that pendulum effect).

## 3. Results (seven-scenario subset: hover, roll/pitch disturbance, altitude disturbance, combined step; yaw, motor-step not re-run)
Old baseline (350 g, 4S/1606 table): T/W 4.64, hover command 0.427, hover current 6.45 A, linear loop stable (max Re s -0.189 1/s), 0.25 rad/s roll kick peaks 1.70 deg and never leaves the +/-2 deg band.

New configuration, gain set v2 unchanged (full table in `rebaseline_results.csv`; 4 mass x 4 propulsion x 2 gain modes = 32 runs):
| Mass | Propulsion estimate | T/W max | Hover cmd | Hover I [A] | Roll peak, 0.25 rad/s kick [deg] | Alt dip [m] |
|---|---|---:|---:|---:|---:|---:|
| B 156 g | (a) 75.6 gf | 1.94 | 0.68 | 2.1 | 2.02 (settles 1.07 s) | 0.035 |
| B 156 g | nominal 135 gf | 3.47 | 0.50 | 2.3 | 1.53 | 0.028 |
| B 156 g | high 196 gf | 5.02 | 0.41 | 2.3 | 1.37 | 0.025 |
| C 201 g | (a) 75.6 gf | 1.50 | 0.78 | 2.9 | 2.52 (1.31 s) | 0.041 |
| C 201 g | nominal | 2.69 | 0.57 | 3.2 | 1.78 | 0.032 |
| E 240 g | (a) 75.6 gf | 1.26 | 0.86 | 3.8 | 3.17 (2.26 s, exceeds 2 s) | 0.047 |
| E 240 g | nominal | 2.25 | 0.63 | 4.0 | 1.76 | 0.034 |
Across all 32 runs: hover command 0.39 to 0.86 (old 0.43); linearised loop stable everywhere (max Re s about -0.19 1/s in every case, a slow integrator-dominated mode); hover altitude error under 1 mm; no motor saturation in the combined step; combined-step position error about 1.2 to 1.4 cm (old 1.2 cm); max tilt 1.6 to 1.8 deg. Rescaled gains ("scaled" rows, rate and altitude gains multiplied by old/new loop gain) restore roughly the old 1.7 deg peak and 0 s settle in every case; the unchanged v2 gains already work because lighter mass and lower inertia raise the loop gain and the 4S table had very high authority, but with the weakest propulsion and heaviest mass (E, (a)) recovery slows to 2.26 s.

**Larger disturbances (supports the PERF-003 proposal; `rebaseline_bigkick.csv`).** The existing 0.25 rad/s kick is too small to test the +/-2 deg criterion. At 0.7 rad/s the roll peak is 4.3 to 5.6 deg (v2, B) and 4.9 deg (E nominal); at 1.0 rad/s 6.2 to 8.0 deg. Settle-to-2-deg times with v2: 1.1 to 1.9 s (B), 1.3 s (E nominal), **4.3 s for E with estimate (a) at 0.7 rad/s**, i.e. the 2 s criterion fails in the heaviest/weakest case in simulation with unchanged gains. Scaled gains give 1.2 to 1.3 s in all those cases.

## 4. Interpretation and limits
- The old 350 g baseline was too heavy and its propulsion table too strong; the new hover throttle is higher (0.39 to 0.86 vs 0.43) and thrust margin lower (T/W 1.3 to 5.6 vs 4.6). Disturbance recovery is similar to the old baseline except in the heavy, weak-propulsion corner.
- Not modelled / still assumed: real ESC, battery sag (voltage fixed at 11.1 V; the sag is only in the propulsion estimate choice), sensors (ideal), thrust-plane/CG offset, drag, kQ 0.006 m, 40 ms motor lag, gyroscopic effects. Gains were not re-derived by a design method; "scaled" is a loop-gain match only.
- Not run: yaw command, motor-step scenario with the internal check suite (`run_all_scenarios` not used because it writes into `reports/scenarios/`). No claim of validation.

## 5. Decisions for the project lead
1. Fastener material and count (steel adds about 43 g in the current CAD).
2. Whether to adopt mass scenario B (about 156 g) as the working sim baseline in `default_config.m`; I did not change it.
3. Accept a thrust-stand test as a gate before relying on any T/W figure.
