# PP Drone MATLAB Simulation

## Purpose and status

This is a first educational simulation scaffold, not an aircraft design validation or flight-ready controller. It contains a propulsion interpolation model, a 6-DOF rigid-body RHS, cascaded controller, explicit-Euler demo driver, visualization, and MATLAB unit tests. Source uses MATLAB features available in approximately R2019b and later; no third-party toolbox is intentionally required.

**Critical model distinction:** The supplied propulsion table is empirical for a 1606 3900 KV motor + Gemfan Hurricane 3016-3 + 4S 14.8 V setup. Current aircraft candidates are 1404 3000 KV + 3S. The simulation currently uses the empirical 4S case as a reference and does not scale it to the proposed 3S aircraft. Replace it with matched propulsion measurements before drawing aircraft performance conclusions.

## Start

From MATLAB, set this directory as the current folder, then run:

```matlab
addpath(genpath(pwd));
cfg = ppdr.default_config();
cfg.simulation.duration_s = 10;
results = run_demo(cfg, true);
```

The demo opens propulsion map and response plots plus a 3D animation. `run_demo(cfg,false)` returns logged results without opening figures.

Repeatable cases are created with `ppdr.default_scenario(name)`: `motor_step`, `hover`, `roll_disturbance`, `pitch_disturbance`, `yaw_command`, `altitude_disturbance`, and `combined_step`. For example:

```matlab
scenario = ppdr.default_scenario('roll_disturbance');
results = run_demo(cfg, false, scenario);
```

Run automated tests from this directory:

```matlab
results = runtests('tests');
table(results)
```

The tests cover measured propulsion points and interpolation bounds, four-motor sums, motor lag, hover-force balance, quaternion kinematics, moment signs, initial controller/mixer behavior, and a 30 s settled-hover hold. They were run in MATLAB R2026b Desktop on 2026-12-20: **14 passed, 0 failed**. The standalone batch executable was not usable in this host environment, so the verified run used MATLAB Desktop's Command Window. Re-run with `runtests('tests')` after changes.

## Interactive flight simulator (Pilot mode + Scenario mode)

```matlab
cd Simulation/MATLAB; addpath(genpath(pwd));
pp_drone_sim            % one window: RC sticks, live 3D view, telemetry, control plots
```

Both modes step the same path, `ppdr.sim_step` (also used by `run_demo`): sensors -> pilot mapping -> `controller_step` (cascaded PID + mixer) -> `propulsion` -> `rigid_body_rhs`. Sticks create controller *references* only. Keys: W/S throttle, A/D yaw, arrows pitch/roll, Space centre, Enter start/pause, R reset, Z arm, L save log (`data/pilot_sessions/`). Flight modes: ANGLE (stick -> attitude angle, drifts like a real self-level quad) and VELOCITY + POS HOLD (stick -> horizontal speed in the heading frame, brakes and holds on release); throttle: ALTITUDE HOLD (stick -> climb rate) or MANUAL COLLECTIVE. Sensors default to ideal (MEAS = TRUE); the checkbox enables a placeholder noise/bias/delay model (`cfg.sensors`, all values unmeasured). Scripted-stick checks without a GUI: `run_pilot_validation` (`reports/PILOT_MODE_VALIDATION.md`).

## Model structure

- `+ppdr/default_config.m`: centralized assumptions and controller/vehicle parameters.
- `data/propulsion_reference_4s.csv`: user-supplied test table (throttle, RPM, thrust in grams, current in amperes).
- `+ppdr/propulsion.m`: piecewise-linear measured-domain interpolation and first-order RPM lag.
- `+ppdr/rigid_body_rhs.m`: ENU/FRD quaternion rigid-body forces and moments.
- `+ppdr/controller_step.m`: simulation-only cascaded position/altitude, attitude, and rate control. Altitude gains and a thrust-table-derived hover feed-forward were tuned against the reference simulation; see the settled-hover result below.
- `run_demo.m`: Scenario-mode driver and result logging (loop body is `+ppdr/sim_step.m`, shared with the app).
- `+ppdr/sim_init.m`, `sim_events.m`, `sim_step.m`, `sensors_step.m`, `pilot_mapping.m`, `telemetry_sample.m`, `pilot_run.m`: shared step, sensor model, RC mapping, telemetry and headless pilot runner. `pp_drone_sim.m`: the interface.
- `visualization/`: result plotting, propulsion map, and animation; no physics calculations.
- `tests/`: MATLAB `functiontests` tests.
- `INTERFACES.md`: shared state, coordinates, units, and module contracts.
- `+ppdr/rigid_body_rhs_REVIEW.md`: independent force/moment sign review and assumptions.

## Assumptions and limitations

- SI units internally; ENU inertial coordinates; FRD body coordinates; scalar-first body-to-ENU quaternion.
- Motor order: front-left, front-right, rear-right, rear-left. Thrust acts body −Z.
- Initial vehicle mass is 0.350 kg per the brief. CAD arm length is estimated at 0.064 m. Inertia, linear drag, motor time constant, reaction-torque/thrust ratio, and starter PID gains are assumptions in `default_config.m`, not measurements.
- With ENU inertial coordinates and FRD body coordinates, level attitude is `[0;1;0;0]` (180° about body X), not the identity quaternion. The controller converts this body-to-ENU attitude to a level-relative quaternion before extracting control Euler angles.
- Gains are gain set v2 (2026-12-20), chosen by linearising the implemented loop; the earlier v1 set was unstable (see `reports/SCENARIO_FINDINGS.md`). Altitude, attitude and position tuning uses the 4S reference curve and assumed 350 g mass; it is a simulation-internal criterion, not aircraft evidence. Scenario regression: `run_all_scenarios`; poles: `analyze_linear_model`; state space: `analyze_open_loop_plant`.
- Propulsion current is tied to the 14.8 V empirical test and is **not voltage-scaled**. Reported power uses the supplied current and configured battery voltage; it is a simple estimate, not a battery model.
- The table starts at 10% throttle; a zero-throttle/zero-RPM/zero-thrust point is inserted as an explicit modeling assumption so the controller can command disarm/idle in simulation.
- The 4S reference thrust curve can produce a hover point for the provisional mass, but this does not establish 3S thrust margin, actual flight time, or thermal limits.
- Numerical integration is forward Euler with quaternion normalization. The current unit suite checks basic functionality and numerical finiteness; it does not establish closed-loop stability, convergence, or physical flight performance. Those require dedicated timestep/gain studies and matched aircraft data.
- Basic linear drag and simplified rotor reaction moments omit blade-element aerodynamics, inflow, ground effect and ground contact, motor/ESC electrical dynamics, battery sag, structural flexibility, sensor noise/bias, and real firmware behavior.
- This code has no hardware I/O and must remain simulation-only. It does not authorize restrained motor testing or flight.

## Next calibration inputs

After hardware is selected and safe measured data exists, update vehicle mass and CG, measured inertia, motor positions, motor response, matched motor/prop RPM-thrust-current curves at actual cell voltages, battery internal resistance/sag, and sensor/controller logs. Keep source data, calibration scripts, model revisions, and prediction residuals under version control and `data/`/`reports/` as appropriate.
