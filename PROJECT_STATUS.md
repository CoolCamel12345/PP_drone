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
- Subagent task assignments and findings are recorded below. All four launched agents completed their assigned modules; no agents are currently active.
- No physical hardware or motor-control interface is connected to simulation code.

## Active Tasks

| Task | Assigned agent | Status | Dependencies | Expected deliverable |
|---|---|---|---|---|
| Lead integration review: configuration, state/log API, test coverage, docs | Codex (lead) | In progress | Component modules delivered | Coherent simulation package and documented limitations |
| Run and inspect seven repeatable scenarios | Codex (lead) | Not started | MATLAB Desktop; test suite passes | Scenario plots and response observations, clearly labeled as simulation |
| Close propulsion candidate interfaces and exact-pair performance evidence | None | Not started | Select/obtain motor and prop sample; appropriate test equipment | Retention fit, thrust/current/temperature results for exact 3S pairing |
| Calibrate model against physical PP Drone data | None | Not started | Hardware build, safe test data, selected matched propulsion | Measured parameters and simulation residual report |

## Agent Overview

No agents are currently active. Four actual subagents were launched and completed in parallel:

| Agent | Assignment | Deliverable/status |
|---|---|---|
| Propulsion Engineering | Interpolate the supplied RPM/thrust/current measurements and model motor response | `+ppdr/propulsion.m`, reference CSV, and propulsion tests delivered. Hand check: 4 × 406 g = 1.624 kgf and 4 × 12.61 A = 50.44 A at the supplied 100% point. Voltage scaling is explicitly not applied. |
| Flight Dynamics | Establish 6-DOF equations, coordinate conventions, and independently check forces/moments | `+ppdr/rigid_body_rhs.m` and self-review note delivered. Hand checks cover hover force balance, `r × F` signs, quaternion convention, and assumed rotor reaction sign. |
| Controls Engineering | Develop cascaded controller, mixer, saturation, anti-windup, and rate settings | `+ppdr/controller_step.m` delivered; initialized controller-state and derivative terms reviewed. Mixer signs derive from FRD axes; actual yaw direction still needs configuration/bench mapping. |
| Simulation and Visualization | Separate plots/animation from physics | `visualization/plot_results.m`, `plot_propulsion_map.m`, and `animate_quad.m` delivered. Displays are based on logged results only. |

Lead integration provides `default_config.m`, `default_scenario.m`, `run_demo.m`, interface documentation, README, and dynamics/controller tests. The complete suite was executed in MATLAB R2026b Desktop and passed (14/14), including a 50 s altitude step case with a 30 s settled hold. The test run exposed and corrected an ENU/FRD level-attitude initialization mismatch and test path cleanup issue. This verifies behavior only within the simplified model; it is not evidence of aircraft performance.

## Blockers

- **Batch MATLAB launch:** The standalone executable exits before tests with a processor-feature error on this host. MATLAB Desktop is installed and usable; the unit suite was run there successfully. This is a batch-launch limitation, not a blocker to MATLAB Desktop testing.
- **Dataset applicability:** The empirical motor table is for 4S 14.8 V and a 1606 3900 KV motor, not the proposed PP Drone 3S/1404 candidate. The model intentionally does not scale the table across voltage or motor types.
- **Assumptions:** 0.350 kg mass, 0.064 m arm length, diagonal inertia, linear drag, 40 ms motor time constant, rotor torque coefficient, and controller gains are preliminary assumptions, not measured values.
- **Controller validation:** The altitude loop is tuned and checked against the reference hover case only. Roll/pitch/yaw disturbances, combined commands, gain robustness, and numerical timestep sensitivity remain to be evaluated. Simulation results are not flight-control readiness.
- **Physical model limits:** Current does not drive battery voltage sag, and the model omits detailed aerodynamics, sensor noise, ground effect, and structural flexibility.
- **Aircraft design blockers remain:** motor/prop retention fit, thrust/current margin for selected hardware, indoor acceptance measurement method, and small-disturbance definition.

## Next Priorities

1. **Complete lead code review and static interface audit.** Check dimensions, state conventions, motor order, units, sign handling, and documentation consistency.
2. **Run and inspect all seven repeatable scenarios** (`motor_step`, `hover`, roll/pitch disturbance, yaw command, altitude disturbance, combined step); tune assumed gains only against clearly labeled simulation criteria.
3. **Review controller response and limitations** with the project lead before treating any simulated behavior as an acceptance result.
4. **Keep simulation and physical aircraft claims separate.** Add a new measured propulsion dataset only after actual compatible hardware is selected and a reviewed measurement procedure yields data.
5. **Return to aircraft-specific calibration** after component and battery interfaces are closed; update mass, CG, inertia, motor/prop curves, and model uncertainty from evidence.

## Approval Notes

The physical hover requirement and staged controls sequence are approved, but the simulation is educational and unvalidated. Major model assumptions are surfaced in `Simulation/MATLAB/README.md` and `+ppdr/default_config.m`; lead decisions on assumptions are not claimed as project-lead approval. No physical test or flight authorization is implied.
