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

The tests cover measured propulsion points and interpolation bounds, four-motor sums, motor lag, hover-force balance, quaternion kinematics, moment signs, and initial controller/mixer behavior. MATLAB and Octave were not available on the Codex environment PATH during initial implementation, so **the tests have not been executed here**. Execute them in MATLAB before relying on outputs and report any failures rather than treating source inspection as a passed test.

## Model structure

- `+ppdr/default_config.m`: centralized assumptions and controller/vehicle parameters.
- `data/propulsion_reference_4s.csv`: user-supplied test table (throttle, RPM, thrust in grams, current in amperes).
- `+ppdr/propulsion.m`: piecewise-linear measured-domain interpolation and first-order RPM lag.
- `+ppdr/rigid_body_rhs.m`: ENU/FRD quaternion rigid-body forces and moments.
- `+ppdr/controller_step.m`: simulation-only cascaded position/altitude, attitude, and rate control.
- `run_demo.m`: closed-loop integration and result logging.
- `visualization/`: result plotting, propulsion map, and animation; no physics calculations.
- `tests/`: MATLAB `functiontests` tests.
- `INTERFACES.md`: shared state, coordinates, units, and module contracts.
- `+ppdr/rigid_body_rhs_REVIEW.md`: independent force/moment sign review and assumptions.

## Assumptions and limitations

- SI units internally; ENU inertial coordinates; FRD body coordinates; scalar-first body-to-ENU quaternion.
- Motor order: front-left, front-right, rear-right, rear-left. Thrust acts body −Z.
- Initial vehicle mass is 0.350 kg per the brief. CAD arm length is estimated at 0.064 m. Inertia, linear drag, motor time constant, reaction-torque/thrust ratio, and starter PID gains are assumptions in `default_config.m`, not measurements.
- Propulsion current is tied to the 14.8 V empirical test and is **not voltage-scaled**. Reported power uses the supplied current and configured battery voltage; it is a simple estimate, not a battery model.
- The table starts at 10% throttle; a zero-throttle/zero-RPM/zero-thrust point is inserted as an explicit modeling assumption so the controller can command disarm/idle in simulation.
- The 4S reference thrust curve can produce a hover point for the provisional mass, but this does not establish 3S thrust margin, actual flight time, or thermal limits.
- Numerical integration is forward Euler with quaternion normalization. Stability, convergence, and controller performance remain unverified until tests and timestep/gain studies are executed.
- Basic linear drag and simplified rotor reaction moments omit blade-element aerodynamics, inflow, ground effect and ground contact, motor/ESC electrical dynamics, battery sag, structural flexibility, sensor noise/bias, and real firmware behavior.
- This code has no hardware I/O and must remain simulation-only. It does not authorize restrained motor testing or flight.

## Next calibration inputs

After hardware is selected and safe measured data exists, update vehicle mass and CG, measured inertia, motor positions, motor response, matched motor/prop RPM-thrust-current curves at actual cell voltages, battery internal resistance/sag, and sensor/controller logs. Keep source data, calibration scripts, model revisions, and prediction residuals under version control and `data/`/`reports/` as appropriate.
