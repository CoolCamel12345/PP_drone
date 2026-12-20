# Simulink Flight Controller — Audit, Architecture and Implementation Plan

Status: **Phase 1 (audit + architecture) complete; proposed, awaiting project-lead review.** Simulation only. Nothing here is flight-validated, and the aircraft is an unbuilt educational prototype. Diagrams: `reports/diagrams/fc_architecture.png`, `reports/diagrams/fc_closed_loop_interfaces.png`. Models: `Simulation/Simulink/fc/PPDrone_FlightController_Arch.slx`, `PPDrone_ClosedLoop_Arch.slx` (skeletons: ports and wiring, both compile; no control logic yet). Built by `Simulation/Simulink/fc/build_architecture.m`; buses by `fc_define_buses.m`.

## 1. Audit of the existing MATLAB implementation

The validated MATLAB code is the **reference**. The Simulink controller must reproduce it, not replace it. Nothing in the validated physics or controller was changed. The one enabling refactor (below) was verified bit-identical.

| Existing item | Where | Reuse in Simulink | Notes |
|---|---|---|---|
| Stick shaping (sensitivity, deadband, expo `(1-e)a+e·a³`) | `pilot_mapping.m` `shape` | Rebuild from standard blocks (Command Processing) | Parameters `cfg.pilot.*` |
| Roll/pitch angle reference `[sr; -sp]·max_angle`, tilt clamp | `pilot_mapping.m`, `controller_step.m` | Rebuild | Pitch stick forward = nose down |
| Yaw reference integrator, ±0.6 rad lead, reset on disarm | `pilot_mapping.m` | Rebuild (integrator + saturation) | |
| Manual collective `clamp(throttle,0,1)` | `controller_step.m` | Rebuild | Altitude hold is a later stage |
| Quaternion → level-relative Euler | `controller_step.m` `quat_to_euler_zyx` | Rebuild from math blocks (State Estimation) | `q_rel = conj([0 1 0 0])⊗q`; ideal-state bypass first |
| Attitude P (kp roll/pitch 4, yaw 2), yaw wrap `atan2(sin,cos)`, rate clamp `[3;3;2]` | `controller_step.m` | Rebuild (Attitude Controller) | `cfg.controller.attitude_*`, `max_rate_radps` |
| Rate PID: clamped integral, D on measurement with `exp(-dt/tau)` filter, output limit | `controller_step.m` `pid` | Rebuild as a reusable PID subsystem ×3 | Gains v2 (DD-011) |
| Anti-windup back-calculation (gain 0.5, when any motor saturates, ki≠0) | `controller_step.m` | Rebuild: sat flag → Unit Delay → rate PID | One-step delay is deliberate; see §5 |
| Mixer `[1 1 1 -1; 1 -1 1 1; 1 -1 -1 -1; 1 1 -1 1]`, clamp `[0,1]` | `default_config.m`, `controller_step.m` | Rebuild (Gain + Saturation + saturation flag) | Order FL,FR,RR,RL |
| Arm gate `u = 0` when disarmed | `sim_step.m` | Rebuild (Safety) | Kill switch and invalid-state cut are additions |
| Altitude PID, position P-D, heading-frame rotation, velocity mode | `controller_step.m` | **Later stages** (not in the inner-loop scope) | |
| Ideal sensor model | `sensors_step.m` | Reuse the same defaults; placeholder noise stays MATLAB-only | |
| Motor lag, propeller table, 6-DOF, Euler, ground clamp | `propulsion.m`, `rigid_body_rhs.m`, now `plant_step.m` | **Reused unchanged, not duplicated** | |

**Gain/parameter single source of truth:** `ppdr.default_config()` → one struct `FC` in the base workspace; Simulink blocks read named parameters (`FC.controller.rate_roll.kp`, …) via `Simulink.Parameter`/workspace variables. Nothing is hard-coded in a block.

**Known behavioural details to reproduce exactly:** D term sign (`-(meas-prev)/dt`); integral clamped *before* use (`I = clamp(I_prev + e·dt)`); the saturation correction uses the *current-step* error and is applied *after* the mixer, so it takes effect on the next step (this is the one-step delay in §5). Initial `prev_measurement` is seeded with the first measured rate, a Unit Delay would start at 0; identical for the zero-rate initial states used in all validation cases (documented difference).

## 2. System architecture (see `fc_architecture.png`)

```
PilotCmd bus ──► [Flight Mode Mgmt]  (later)
      │             ▲ failsafe_active (z⁻¹)
      ├────────► [Command Processing] ──att_cmd──► [Attitude Ctrl] ──rate_ref──► [Angular-Rate Ctrl] ──effort──► [Motor Mixer] ──u_cmd──► [Safety/Failsafe] ──► MotorCmd bus
SensorBus ─► [State Estimation] ─euler────────────────┘                  omega ───┘          ▲   │ sat_flag ──z⁻¹──► (anti-windup)
                                    [Altitude Ctrl] (later) ──collective──► (switch: manual / altitude) ──► mixer
```

Eight subsystems from the project brief: Command Processing, Flight Mode Management, State Estimation, Attitude Controller, Angular Rate Controller, Altitude Controller, Motor Mixer, Safety and Failsafe Management. **Green** = built in the inner-loop stage (Phases 2–3). **Orange** = Flight Mode Management and Altitude Controller, stubs for a later stage. Cascade order (inner first): rate → attitude → (later) altitude → position. Fixed-step discrete, Ts = 2 ms (single rate, to be equivalent to MATLAB; multi-rate later).

## 3. Interface definitions (`Simulink.Bus`, `fc_define_buses.m`)

SI units; world ENU; body FRD; quaternion scalar-first body→ENU; motor order FL,FR,RR,RL.

| Bus | Elements (dimension) |
|---|---|
| **PilotCmd** | `sticks`[4] (throttle, roll, pitch, yaw, normalised), `arm`, `kill`, `flight_mode` (0 angle / 1 velocity), `thr_mode` (0 altitude / 1 manual) |
| **SensorBus** | `gyro_radps`[3] body FRD, `accel_mps2`[3] specific force (reserved), `baro_alt_m`, `pos_enu_m`[3], `vel_enu_mps`[3], `q_sim_wxyz`[4] (**sim-only** ideal attitude; estimator bypass) |
| **StateEst** | `q_wxyz`[4], `euler_rad`[3] level-relative, `omega_radps`[3], `pos_enu_m`[3], `vel_enu_mps`[3], `valid` |
| **MotorCmd** | `u`[4] in [0,1], `armed` |
| **FCDiag** | `att_ref_rad`[3], `att_err_rad`[3], `rate_ref_radps`[3], `rate_err_radps`[3], `rate_effort`[3], `collective`, `u_raw`[4], `sat_flag` |

Hardware swap points: `SensorBus` (simulated sensors → real IMU/baro drivers) and `MotorCmd` (→ ESC output). `q_sim_wxyz` is the only sim-only element; a complementary-filter estimator will later replace it.

## 4. How Simulink interfaces with the existing physics

No second physics model. `ppdr.plant_step(state, u, cfg, dt)` is the single physics step (motor/propeller model + 6-DOF + explicit Euler + ground clamp); `ppdr.sim_step` (MATLAB simulator, scenarios, GUI) and the Simulink plant block both call it. `ppdr.plant_step_flat` is a thin vector wrapper (17-state in/out, plus accelerometer specific force, thrusts, current) called from a MATLAB Function block via `coder.extrinsic`. The Simulink plant holds the 17-element state in a Unit Delay. The disturbance kick is added to the state as in `sim_events`. Simulation-only (extrinsic calls do not generate code; fine, since hardware code generation is out of scope).

**Refactor verification (this phase):** unit tests 24/24; all seven scenarios bit-identical to the committed code (max difference 0 on position, motor RPM, quaternion); `run_all_scenarios` 55/55; `run_pilot_validation` 44/44.

## 5. Implementation plan and validation gates

| Phase | Build | Gate (must pass before next) |
|---|---|---|
| 2 | Inner-loop controller from standard blocks, driven by the existing signals | **T1** controller-only: same logged inputs → same `u` as `controller_step` (expect ~1e-15); **T2** closed loop vs `ppdr.sim_step` pilot mode (angle + manual) with identical sticks/initial states. Document every difference. |
| 3 | Clearly separated subsystems: references, attitude P, rate PID ×3 (library block), mixer + saturation, safety arm gate; tunable parameters | Re-run T1/T2 on the final structure; signal dimensions/units documented per port |
| 4 | `PPDrone_ClosedLoop.slx` | Hover, roll/pitch/yaw commands, motor response, disturbance rejection, desired-vs-actual attitude, compared with MATLAB; plots in `reports/fc/` |
| Later | State estimator (complementary filter), altitude controller, position/flight modes, failsafe logic, live pilot input/telemetry | Each with its own equivalence/behaviour gate |

Expected, documented differences: Unit Delay initial conditions (above); noisy-sensor mode is not reproducible against MATLAB (different RNG), so equivalence is tested with ideal sensors.

## 6. Open items for the project lead

DD-011 gain set v2 approval; roll sign convention in `controller_step.m`; the unused angular-damping parameter; and approval of this architecture (DD-013, proposed).
