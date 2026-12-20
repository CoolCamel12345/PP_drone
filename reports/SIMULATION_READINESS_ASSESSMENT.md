# Simulation Readiness Assessment — PP Drone (2026-12-20)

**Status: proposed, for project-lead review.** Nothing below is a requirement, test acceptance, flight approval or safety finding. The aircraft is an unbuilt educational prototype. Detail and evidence: [SCENARIO_FINDINGS.md](SCENARIO_FINDINGS.md), `reports/scenarios/`.

## Bottom line

The simulation is now **internally consistent and numerically sound**: equations match independent hand calculations, the closed loop is stable for the assumed plant, and seven scenarios behave plausibly. It is **not validated against any real aircraft**, and it cannot be until measured propulsion and mass properties exist. It is a good tool for learning, for choosing controller structure, and for finding bad ideas early. It is not yet a basis for predicting hover margin, flight time or stability of the real 3S/1404 build. The most useful result of this session is that the *previous* gains were unstable; that was only visible after linearising the implemented code.

## 1. Verified (internal consistency, evidence retained)

| Item | Evidence |
|---|---|
| Force/moment signs, frame conventions, quaternion handling | 24/24 automated tests; 12 hand-derived A/B entries match the numerically linearised plant to < 0.1 % (`analyze_open_loop_plant`) |
| Hover force balance and electrical bookkeeping | Steady thrust = m g (3.4335 N); hover current equals 4 × table current at the hover command |
| Motor lag, propulsion table interpolation | 63 % rise time 0.040 s = τ; 60 % thrust equals table value; vertical acceleration matches (T−W−c v)/m |
| Closed-loop stability at hover, baseline v2 | All poles in left half plane (slowest −0.189, least damped ζ = 0.37); two independent methods agree to < 1 % (hand lateral model vs Jacobian of the implemented code) |
| Robustness to the *assumed* plant being wrong | Baseline v2 and gentle stay stable with motor lag ×3 and inertia ×0.7/×1.3. Aggressive does not (motor lag ×3) |
| Seven scenarios | 55 of 55 internal checks pass; recovery from roll/pitch kick (1.7° peak), yaw step (0.7° overshoot), altitude kick (2.7 cm), combined step (1.2 cm final error, tilt 1.6°) |
| Numerical step size | < 0.3 % change in combined-step results from dt 4 ms → 0.5 ms |
| Simulink roll loop | Matches its own linear model to 1e-10; layout fixed and re-run (this checks Simulink against its own assumptions, not against reality) |

## 2. Defects found and fixed this session

Unstable lateral loop (+0.054 1/s) and yaw loop (+0.035 1/s) with the previous gains; altitude loop with ~3 % gain margin (unstable at 2× motor lag); scenario initial conditions silently ignored; no floor (fell 7.9 m); unused angular-damping parameter (reported, not applied). All gain changes are in `default_config.m` and are still assumptions.

## 3. Uncertain (cannot be resolved by more simulation)

1. **Propulsion is the wrong hardware.** Table is 1606 3900KV + 3016 prop on 4S (T/W ≈ 4.6 at full throttle). Candidate is 1404 3000KV on 3S, likely much lower thrust per motor and different slope dT/du. The loop gains depend directly on that slope (the altitude loop gain is ∝ it). No voltage scaling, no sag, no thermal limit.
2. **Mass, CG, inertia, arm length** are estimates (0.350 kg, diagonal 5e-4/5e-4/8e-4, 0.064 m). Stability held at ±30 % inertia but hover command, thrust margin and rates scale with all of them.
3. **Motor + ESC response** is a single 40 ms first-order lag with no slew limit, no saturation dynamics, no braking limit. Real ESC behaviour (especially low-RPM, regen/braking, desync) is absent. This is the dominant stability sensitivity found.
4. **Reaction-torque ratio kQ = 0.006**, spin directions and prop handedness: yaw authority is proportional to kQ and the yaw gains were set from it. A factor-of-two error would shift yaw performance noticeably.
5. **Roll-sign correction in `controller_step.m`** (north reference needs negative roll) is internally consistent with the test suite but is still awaiting project-lead confirmation (open item from the handoff). It must also be confirmed against the actual flight-controller axis convention.
6. Drag, rotor flapping, ground effect, propeller-wash recirculation indoors, prop inflow, gyroscopic prop torque, battery sag: all absent. Ground effect matters for the indoor 1 m hover.

## 4. Missing model content (improvement list, in rough priority)

1. Sensor chain: a placeholder noise/bias/delay model now exists (`cfg.sensors`, off by default; every value unmeasured) and the app shows MEAS vs TRUE. Still needed: real IMU/estimator characteristics and filtering before any statement about noise or jitter.
2. Multi-rate controller (rate loop at gyro rate, outer loops slower) and discrete-time implementation with realistic computation delay; configured rates are currently unused.
3. Motor/ESC model with slew, saturation, desaturation/mixer priority (airmode), battery voltage sag and voltage-scaled thrust.
4. Replace the 4S table by measured 3S/1404 thrust, RPM and current, or manufacturer data (dated and cited) once the motor/prop pair is fixed. Then re-run `analyze_linear_model`, because the gains must be re-derived.
5. Rigid-body parameters from CAD (CG, inertia) and later a bifilar/pendulum measurement.
6. Wind/gust and ground-effect disturbance; Monte-Carlo over the uncertain parameters in §3 with a stability pass/fail rate.
7. Decide on the unused angular damping, and consider a simple blade-flapping/prop drag term only with data.
8. Full-model Simulink integration (6-DOF in Simulink with the same equations) for visualisation and cross-check; currently only the roll loop exists in Simulink.

## 5. Gates before any hardware integration (proposed; project lead decides)

- Matched propulsion data for the exact motor/prop/battery, with thrust/current margin stated, and gains re-derived on it.
- Sensor and ESC models added and the baseline re-verified stable under parameter spread (Monte-Carlo, not single points).
- Confirmation of axis and sign conventions against the chosen flight controller documentation.
- Hardware-in-the-loop style bench steps only after the above: motor direction/prop check without props, props-off arming test, tethered low-throttle test, each with explicit project-lead approval. The first flight should use the vendor-supported baseline flight behaviour, not this custom controller (per AGENTS.md); this simulation's cascaded PID has not earned flight trust.
- Hover acceptance test definition (instrumentation, small-disturbance definition) still open in DESIGN_DECISIONS.md.

## 6. Readiness verdict (proposed)

| Use | Ready? |
|---|---|
| Learning, structure of the controller, qualitative loop behaviour | Yes |
| Comparing relative effect of gains | Yes, with the stated plant |
| Predicting hover margin, flight time, current draw for the 3S/1404 build | **No** (wrong propulsion data) |
| Predicting noise/jitter behaviour | **No** (no sensor model) |
| Basis for flying a custom controller | **No** |
| Next planned step: Blender/visualisation | Deferred at the project lead's instruction |
