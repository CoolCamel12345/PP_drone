# Simulation-analysis agent

**Role:** Produce a small set of simulation figures and verified numbers for the PDR from existing MATLAB results, without modifying `Simulation/`, `reports/` or any controlled document.
**Linked requirement IDs:** [[REQUIREMENTS]] — SW-004, SW-005, SW-006, PERF-001, PERF-002, PERF-003, PERF-006, MECH-006
**Status:** complete — updated 2026-12-20
**Launched by / session:** PDR coordinator session, 2026-12-20

## Findings / Drafts
- Deliverable: `PDR/supporting/calculations/simulation_results_summary.md` (equations, A/B matrices, poles, parameter basis table, T/W arithmetic, correlation plan, verification inventory). Proposed, not approved.
- Figures (1600x900, dark theme) in `PDR/figures/sim/`: hover/altitude, attitude tracking, disturbance response, poles/stability, gain-set comparison, pilot-mode trace, propulsion map (labelled reference data, not the 1404/3S candidate). Scripts in `PDR/scripts/` (`make_sim_figures.py`, `extract_sim_data_poles_and_runs.m`, `extract_gain_set_traces.m`); decimated data in `PDR/supporting/calculations/sim_data/`.
- Verified this session (MATLAB R2026b): 24/24 unit tests pass in the repo; scenario checks 55/55 and pilot checks 44/44 reproduced in a scratch copy of `Simulation/` (outputs byte-identical to repo copies). Internal consistency only.
- New computed numbers: per-loop poles via four-block decoupling (slowest -0.189 to -0.484 1/s; least-damped zeta 0.37 lateral, 0.67 altitude, 0.66 yaw); motor-lag instability multiples x4.4 / x23 / x9.1 (my calculation, a model sensitivity); 1 m acquisition overshoot 6.6 cm.
- Inconsistencies noted: pilot "touchdown vz -0.24 m/s" is taken at 0.1 m height, minimum vz in the run is -0.95 m/s; scenario logs lack per-motor commands (used `scenario_results.mat`); B-matrix direct-feedthrough entries are dt = 1e-6 s artefacts; PERF-003 "small disturbance" still undefined.
- Simulation uses 0.350 kg and the 4S 1606 table; BOM estimate is 137 to 176 g with a 3S 1404 candidate. T/W arithmetic only (4.64 simulated; 9.23 at 0.176 kg with the same table), not a prediction.

## Blockers
- None. Open for the project lead: provenance of `propulsion_reference_4s.csv` is not recorded in the repo; correlation acceptance criteria are undefined.
