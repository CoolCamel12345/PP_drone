# PP Drone — Project Status

**As of:** 2026-12-20
**Project lead:** Warren Schindler
**Repository branch:** `codex/airframe-design`
**Status owner:** Codex maintains this snapshot from repository evidence; it does not replace project-lead approvals.

## Executive Summary

PP Drone is an educational first-quadcopter project supporting a longer-term eVTOL learning goal. The physical aircraft remains in concept work and has not been assembled or flown. On 2026-12-20 the project lead approved the initial 1 m, 30 s indoor hover criteria and staged baseline/custom-PID approach. The project has now begun **Plan Phase 3 — Simulation and controls development** with a modular MATLAB scaffold. Four specialized agents completed independent propulsion, dynamics, controls, and visualization deliverables; the lead integrated their interfaces, added configuration, a scenario driver, and tests.

## Completed Work

- Project mission and core engineering documentation are present and version controlled.
- Approved initial hover objective and staged controls sequence are recorded in `REQUIREMENTS.md`, `DESIGN_DECISIONS.md`, and `TEST_PLAN.md`.
- Preliminary hardware candidate BOM, dimensional gap list, and first mass estimate are documented in `BOM.md`; hardware choices remain candidates.
- MATLAB scaffold exists under `Simulation/MATLAB/`: shared interface contract, centralized config, 4S reference data, empirical interpolation/motor lag, 6-DOF RHS, cascaded PID, integrated scenario driver, plots/animation, README, and MATLAB unit tests. MATLAB R2026b Desktop test run completed 2026-12-20: 14 passed, 0 failed.
- Improved altitude simulation tuning: reference-curve hover feed-forward and revised altitude gains settle by 20 s in a 1 m step test, then remain between 1.003 m and 1.018 m through 50 s; final vertical speed is about 0.0002 m/s. This is internal consistency only, not hardware performance.
- Completed motor trade study: BETAFPV 0702 II 30000KV is a 1S micro-whoop motor and does not fit the current 3-inch/3S propulsion, mount, or estimated-mass envelope. Keep iFlight XING2 1404 3000KV as a candidate, pending exact propeller retention and matched 3S performance evidence. See `reports/MOTOR_TRADE_0702_1404.md`.
- The propulsion test data is clearly scoped to a 1606 3900 KV + Gemfan 3016-3 + 4S 14.8 V reference configuration. It is not validation of the current candidate aircraft (1404 3000 KV + 3S).
- Simulink/System Composer roll-loop v1 in `Simulation/Simulink/` (2026-12-20, uncommitted): placeholder-parameter state-space plant, rate-PI + angle-P controller, three gain sets, pole analysis plots in `reports/`, and a six-component System Composer architecture with Simulink behaviours that simulated a 10 deg step (peak 9.98 deg). Controller comparison script and diagrams are written but not yet run; plant values are placeholders, not aircraft data.
- **Physics validation milestone (2026-12-20, uncommitted, run in MATLAB R2026b batch mode):** new first-principles checks in `Simulation/MATLAB/tests/test_physics_validation.m`. Four defects were confirmed by failing checks and then fixed: (1) motor x/y positions in `default_config.m` duplicated FL/RL and swapped FR (now FL,FR,RR,RL per INTERFACES.md); (2) config field `k_yaw_moment_per_thrust_m` did not match the `yaw_moment_coefficient_m` read by `rigid_body_rhs`, so yaw reaction torque was silently zero; (3) `controller_step` roll setpoint had the wrong sign for north (+Y) references, so lateral position control was unstable (4 s test: -5.8 m for a +0.3 m command; now converges); (4) `run_demo` logged raw Euler angles (level read 180 deg roll). One existing test (`testPositiveRollMix`, now `testNorthReferenceRollMix`) had encoded defect 3 and was corrected. Suite: 24 passed, 0 failed. This is internal-consistency evidence only. The earlier altitude tuning predates these fixes (its test still passes) but the full scenario set has not been re-run.
- Simulink roll-loop comparison executed 2026-12-20 (`compare_controllers`; two script bugs fixed first): three controllers, 10 deg step, overshoot 0 / 0 / 0.46 %, 2 % settling 2.14 / 1.10 / 0.54 s, least-damped zeta 0.78 / 0.71 / 0.34; Simulink matches the linear model to <1e-9 deg (expected, as the plant is linear). Plant values are placeholders. Outputs: `reports/roll_controller_comparison.{png,csv}`.
- Architecture diagram export ran but the System Composer layout is defective: all six components were stacked at one position (`arrangeSystem` failed silently). A manual placement fix is written in `build_quad_models.m`; applying it to the saved `.slx` and re-exporting was blocked by MATLAB licensing error 5013 (see Blockers). The other six diagram PNGs in `reports/diagrams/` exported.
- Obsidian/multi-agent setup added: `CLAUDE.md`, `agents/README.md`, `PP_Drone_Dashboard.canvas`.
- Subagent task assignments and findings are recorded below. All four launched agents completed their assigned modules; no agents are currently active.
- No physical hardware or motor-control interface is connected to simulation code.

- **Scenario re-run and loop analysis (2026-12-20; MATLAB R2026b batch):** seven scenarios, 55 internal checks pass, 24/24 tests pass. Found and fixed: unstable lateral and yaw loops and a ~3 % altitude gain margin in the v1 gains, ignored scenario initial conditions, no ground plane. Unused `angular_damping` parameter reported, not applied. State-space (`analyze_open_loop_plant`), closed-loop poles (`analyze_linear_model`), 4-set 6-DOF controller comparison, and Simulink layout fix delivered. See `reports/SCENARIO_FINDINGS.md` and `reports/SIMULATION_READINESS_ASSESSMENT.md`. Simulation only; nothing validated against hardware.

- **Interactive flight simulator (2026-12-20; MATLAB R2026b batch, not run interactively on a desktop):** `pp_drone_sim` (Pilot + Scenario mode, virtual RC, live 3D, telemetry, control plots) on a shared `ppdr.sim_step`; `run_demo` results bit-identical after refactor; optional placeholder sensor model; heading-frame defect in the position loop found and fixed. 24/24 tests, 55/55 scenario checks, 44/44 pilot-mode checks. See `reports/PILOT_MODE_VALIDATION.md`. Simulation only; Blender deferred by project-lead instruction.

- **Simulink flight-controller Phase 1 (2026-12-20):** audit, bus interfaces and an eight-subsystem architecture skeleton (`Simulation/Simulink/fc/`, compiles, no control logic yet); `ppdr.plant_step` extracted from `sim_step` as the single shared physics step (bit-identical on all seven scenarios; 24/24, 55/55, 44/44). DD-013 approved by the project lead; DD-011 accepted; DD-014 records the angular-damping and roll-sign decisions. A System Composer control-loop schematic was added (`Simulation/Simulink/fc/PPDrone_ControlLoop_SysComposer.slx`, `reports/diagrams/fc_system_composer.png`). See `reports/FLIGHT_CONTROLLER_ARCHITECTURE.md`. Phases 2 to 4 (reproduce, build inner loops, integrate) not started.

- **Mechanical concept sprint (2026-12-20):** four airframe concepts in `Mechanical/` (Blender models + 20 renders, parametric FreeCAD masters, STEP/STL, comparison, progress log). Geometric checks pass (prop gaps, clearances, watertight meshes, FreeCAD recompute). Not structurally analysed; hardware dims are placeholders; Blender and FreeCAD layouts differ in detail. Concept B proposed as direction (DD-015, awaiting approval). Start at `Mechanical/README.md`.

## Active Tasks

| Task | Assigned agent | Status | Dependencies | Expected deliverable |
|---|---|---|---|---|
| Mechanical concept sprint: FreeCAD parametric models | freecad-cad-engineer (subagent) | Done 2026-12-20 | `Mechanical/design_notes/CONCEPT_SPEC.md` | FreeCAD masters, STEP/STL, validation; see `agents/freecad-cad-engineer.md` |
| PDR mechanical expansion: part drawings (B-01 to B-08), modularity, electronics-integration renders and overlays | mechanical-drawings and component-integration (subagents) | Done 2026-12-20 | FreeCAD master read-only | `PDR/mechanical/`, `PDR/renders/integration/`, deck slides 20-24 and 31-38; findings R-17, R-18; Blender vs FreeCAD layout decision (R-14) open |
| Concept B full FreeCAD assembly (Mechanical/Concept_B_CAD) | concept-b-cad-engineer (subagent) | Complete (geometric checks only; not approved) | Existing master and scripts (read-only) | See `agents/concept-b-cad-engineer.md` |
| Preliminary Design Review package (deck, PDF, BOM workbook, supporting docs) | component-research, blender-render, simulation-analysis (subagents) | Done 2026-12-20; proposed for supervisor review | Mechanical, Simulation, repo audit | `PDR/` (see `PDR/README.md`); recommendation: ready to proceed with conditions; PDF from an independent renderer, PPTX not opened in PowerPoint/Keynote |
| Lead integration review: configuration, state/log API, test coverage, docs | Codex (lead) | In progress | Component modules delivered | Coherent simulation package and documented limitations |
| Run and inspect seven repeatable scenarios | Claude Code (lead) | Done 2026-12-20 | MATLAB R2026b batch | `reports/SCENARIO_FINDINGS.md`, `reports/scenarios/`; gain set v2 proposed as DD-011 |
| Close propulsion candidate interfaces and exact-pair performance evidence | None | Not started | Select/obtain motor and prop sample; appropriate test equipment | Retention fit, thrust/current/temperature results for exact 3S pairing |
| Calibrate model against physical PP Drone data | None | Not started | Hardware build, safe test data, selected matched propulsion | Measured parameters and simulation residual report |

## Agent Overview

No agents are currently active. (PDR session: three further subagents, `agents/component-research-agent.md`, `blender-render-agent.md`, `simulation-analysis-agent.md`, completed.) Four actual subagents were launched and completed in parallel:

| Agent | Assignment | Deliverable/status |
|---|---|---|
| Propulsion Engineering | Interpolate the supplied RPM/thrust/current measurements and model motor response | `+ppdr/propulsion.m`, reference CSV, and propulsion tests delivered. Hand check: 4 × 406 g = 1.624 kgf and 4 × 12.61 A = 50.44 A at the supplied 100% point. Voltage scaling is explicitly not applied. |
| Flight Dynamics | Establish 6-DOF equations, coordinate conventions, and independently check forces/moments | `+ppdr/rigid_body_rhs.m` and self-review note delivered. Hand checks cover hover force balance, `r × F` signs, quaternion convention, and assumed rotor reaction sign. |
| Controls Engineering | Develop cascaded controller, mixer, saturation, anti-windup, and rate settings | `+ppdr/controller_step.m` delivered; initialized controller-state and derivative terms reviewed. Mixer signs derive from FRD axes; actual yaw direction still needs configuration/bench mapping. |
| Simulation and Visualization | Separate plots/animation from physics | `visualization/plot_results.m`, `plot_propulsion_map.m`, and `animate_quad.m` delivered. Displays are based on logged results only. |

Lead integration provides `default_config.m`, `default_scenario.m`, `run_demo.m`, interface documentation, README, and dynamics/controller tests. The complete suite was executed in MATLAB R2026b Desktop and passed (14/14), including a 50 s altitude step case with a 30 s settled hold. The test run exposed and corrected an ENU/FRD level-attitude initialization mismatch and test path cleanup issue. This verifies behavior only within the simplified model; it is not evidence of aircraft performance.

## Blockers

- **MATLAB services (2026-12-20):** batch launch works but fails intermittently with error 5013 (communication with MathWorks services); it blocked the architecture re-export.
- **Batch MATLAB launch (earlier note):** The standalone executable exits before tests with a processor-feature error on this host. MATLAB Desktop is installed and usable; the unit suite was run there successfully. This is a batch-launch limitation, not a blocker to MATLAB Desktop testing.
- **Dataset applicability:** The empirical motor table is for 4S 14.8 V and a 1606 3900 KV motor, not the proposed PP Drone 3S/1404 candidate. The model intentionally does not scale the table across voltage or motor types.
- **Assumptions:** 0.350 kg mass, 0.064 m arm length, diagonal inertia, linear drag, 40 ms motor time constant, rotor torque coefficient, and controller gains are preliminary assumptions, not measured values.
- **Controller validation (updated 2026-12-20):** v2 gains verified stable for the assumed plant only; the sensor chain, ESC model, multi-rate timing and matched propulsion data are absent. Earlier note: the altitude loop was tuned and checked against the reference hover case only. Roll/pitch/yaw disturbances, combined commands, gain robustness, and numerical timestep sensitivity remain to be evaluated. Simulation results are not flight-control readiness.
- **Physical model limits:** Current does not drive battery voltage sag, and the model omits detailed aerodynamics, sensor noise, ground effect, and structural flexibility.
- **Aircraft design blockers remain:** motor/prop retention fit, thrust/current margin for selected hardware, indoor acceptance measurement method, and small-disturbance definition.

## Next Priorities

0. **Project-lead hands-on test** of `pp_drone_sim` (mouse-drag sticks and desktop frame rate were not exercised headless); report usability issues.
1. **Project-lead review** of `reports/SIMULATION_READINESS_ASSESSMENT.md`, gain set v2 (DD-011), the roll-sign convention in `controller_step.m`, and the angular-damping decision.
2. Add a sensor model (IMU noise/bias/delay), multi-rate controller timing, and a motor/ESC + battery-sag model; re-verify stability under parameter spread (Monte-Carlo).
3. Obtain matched 3S/1404 propulsion data (or cited manufacturer data) and re-derive gains; update mass, CG, inertia from CAD.
4. Full-model Simulink 6-DOF cross-check and visualisation. Blender integration is deferred by project-lead instruction until the simulation is right.
4b. **Simulink flight controller:** project-lead review of DD-013, then Phase 2 (inner-loop controller from standard blocks, equivalence T1/T2 against `controller_step`).
5. **Keep simulation and physical aircraft claims separate.** No custom-controller flight without staged bench readiness and explicit project-lead approval.

## Approval Notes

The physical hover requirement and staged controls sequence are approved, but the simulation is educational and unvalidated. Major model assumptions are surfaced in `Simulation/MATLAB/README.md` and `+ppdr/default_config.m`; lead decisions on assumptions are not claimed as project-lead approval. No physical test or flight authorization is implied.


## PDR deck update (2026-12-20)
- PDR deck is now 96 slides. New primary design `Mechanical/Concept_B_CAD` (23 part files, 118-solid assembly, STEP/STL, CB-00..CB-09 drawings) is integrated as slides 20-25 plus appendix sheets A1-A10. Earlier FreeCAD master and Blender layout slides are tagged superseded; drawings B-01..B-08 and integration renders still describe the earlier master and need regenerating.
- New risk R-19 (mass 222.9 g excl. fasteners vs 137-178 g budget; scaled T/W about 1.36-1.75, low confidence). Access findings: M2 motor/FC screws blocked in assembled state; M3 hex 2.5 mm vs 1.5 mm in BOM.
- Completed subagents: mechanical-drawings, component-integration, concept-b-cad-engineer, sim-propulsion, structural-analysis, motor-fit-research, thrust-stand. No active agents.
- 2026-12-21 (late): PDR section 10 hardware-arrival runbook (8 slides, 104 total); theoretical performance estimates (data/performance_estimates_2026-12-21.json, unvalidated); unbuilt/untested thrust stand design in ThrustStand/ (decisions pending: ESC route, abort limits, budget treatment); fasteners: aluminium + off-the-shelf nylon (project-lead decision); LW CAD motor pattern changed to Ø9 mm bolt circle (slots cover square too), caliper check required before printing CB05. Strut v3 / plate-border tweaks await decision.
- Local commits unpushed; PPTX not yet opened in PowerPoint/Keynote.

## Lightweight variant (2026-12-20, proposed, not approved)
- `Mechanical/Concept_B_CAD_LW/` (copy of Concept_B_CAD): no skids, tapered I-section arms, 2.4 mm honeycomb plates, honeycomb battery tray, cosmetic prop models. Printed mass upper bound 109.7 -> 81.4 g; 0 interference pairs. Drawings, renders, BOM and PDR deck NOT regenerated for it; no stress or print testing. See `LIGHTWEIGHT_CHANGES.md`.

## 2026-12-21 items 5-10 (proposed results, not approvals)
- Completed agents: sim-propulsion-agent, structural-analysis-agent (reports/, reports/structural/). Deck: 96 slides, now describes the lightweight design (slides 20-26), drawings CB-00..CB-09 (no CB-08), risks R-20, R-21.
- Project lead decisions (chat, 2026-12-21): lightweight variant is the working design; roughly 5 deg PERF-003 disturbance approved (REQUIREMENTS.md/TEST_PLAN.md NOT edited); no in-depth FEA (SolidWorks later); simulation updates deferred, see reports/sim_parameters_to_update_at_assembly.md; lightweight fasteners preferred (aluminium for loaded joints, nylon elsewhere, to confirm).
- Open: strut v3 / plate border / arm groove tweaks (structural report) not applied; motor frame hole pattern (9 mm circle vs 9x9 square) and motor height must be checked against delivered motor before printing CB05; Gemfan 3016 hub holes unconfirmed; Amazon prices need a browser; thrust-stand test is the gate for T/W; cable-path test not re-run for LW.

- PDR overview deck (5-minute read): `PDR/PP_Drone_PDR_Overview.pdf`, rebuilt each iteration with `PDR/scripts/build_overview.py`. LW CAD: strut v3, border/groove tweaks applied 2026-12-21 (printed 81.4 g).
