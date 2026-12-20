# Scenario Re-run, Defects Found and Corrections (2026-12-20)

**Scope:** seven `ppdr.default_scenario` cases on the 6-DOF model, plus linearisation, pole analysis and controller comparison. **Simulation only.** Plant values (mass 0.350 kg, arm 0.064 m, inertia, 40 ms motor lag, kQ, drag) are assumptions; propulsion is the 1606 3900KV / 4S reference table, not the 1404 3000KV / 3S candidate. "PASS" below means internally consistent with an independent hand calculation, never "validated against the aircraft". Status of every item here is *proposed* until the project lead reviews it.

Reproduce (MATLAB R2026b, batch):
`cd Simulation/MATLAB; matlab -batch "addpath(genpath(pwd)); run_all_scenarios; compare_full_controllers; analyze_open_loop_plant; analyze_linear_model"`
Artefacts: `reports/scenarios/` (plots, logs, per-scenario check CSVs, `summary.csv`, `controller_comparison_6dof.csv`, `linear_analysis.txt`, pole and step plots).

## 1. What the first re-run (original gains) showed

Run on the model as left by the previous session, 10 of 55 checks failed (7 of 7 scenarios affected except hover). Two things stood out, and both were real, not test artefacts.

| Symptom | Root cause (confirmed) | How it was confirmed |
|---|---|---|
| Roll/pitch disturbance never decayed; ±5 to 9° tilt limit cycle, 0.13 m wander for 40 s | **Lateral position loop linearly unstable**: closed-loop pole +0.054 1/s at 2.77 rad/s. Inner (rate) loop too slow (kp 0.0015) relative to the 1 rad/s position loop and 4 rad/s attitude loop | A 0.005 rad/s kick grew ×3 per 20 s (exponential, so linear, not a limit-cycle-only effect); with position gains zeroed the same kick decayed to 0. Numerical Jacobian of the implemented loop gave +0.0538 |
| Yaw step 20° overshot to 33.6° (+14°) | **Yaw loop unstable/under-damped**: pole +0.035 at 0.51 rad/s. Yaw torque authority is tiny (kQ = 0.006), so rate kp 0.001 gave only ~0.12 1/s of rate damping, less than the 2 1/s attitude loop it serves (inner loop slower than outer) | Linearisation; sweep showed stability only for rate kp ≥ 0.005 and overshoot < 1° only for kp ≥ 0.04 |
| Altitude loop apparently fine, but fragile | **Altitude velocity-feedback loop gain ≈ 44 1/s behind a 40 ms motor lag and 50 ms filter: ~3 % gain margin.** Nominal pole pair at 22 rad/s had ζ = 0.01. Doubling motor lag to 80 ms gave +0.95 1/s (unstable) for *every* gain set | Linearisation with perturbed tau; analytic third-order criterion τ₁+τ₂ > τ₁τ₂K (0.090 vs 0.087 nominal) agrees |
| Disturbances applied at t = 2 s hit a vehicle still climbing (z ≈ 0.5 m), mixing climb and disturbance response | **Scenario fields `initial_position_m` etc. were dead**: `run_demo` read only `cfg.simulation.initial_*`, so scenarios could not start anywhere but the ground | Code read; time series showed z = 0.49 m at disturbance time |
| `motor_step` fell to z = −7.9 m | **No ground contact**: at 10 % command thrust < weight and the vehicle fell through the floor | Min z of the log |
| `cfg.vehicle.angular_damping_Nm_per_radps` has no effect | **Dead parameter**: `rigid_body_rhs` never applies it | Hand-derived lateral model with damping predicted −0.094 ± 2.65j; the code gave +0.05 ± 2.77j; removing the term from the hand model closed the gap (see §3) |

## 2. Corrections made (all in simulation code, none in controlled documents)

1. `+ppdr/default_config.m`: gain set v2. Roll/pitch rate kp 0.0015→0.004, ki 0.0005→0.0013, kd 2e-5→5e-5. Yaw rate kp 0.001→0.04, ki 0.0002→0.02. Altitude kp 0.4→0.25, ki 0.02→0.04, kd 1.0→0.20, D filter 0.05→0.02 s. Attitude and position gains unchanged. Chosen by sweeping the numerically linearised *implemented* loop, then re-checking in the time domain. These remain assumptions.
2. `run_demo.m`: honours `scenario.start_at_hover` (starts at the reference altitude on the hover trim); adds a minimal flat ground plane (z ≥ 0, no friction, no attitude constraint).
3. `+ppdr/default_scenario.m`: roll/pitch disturbance, yaw, altitude disturbance and combined-step scenarios now start at hover; `hover` and `motor_step` still start on the ground.
4. **Not changed, deliberately:** the unused angular-damping parameter. Applying an assumed 2e-4 N·m·s/rad would add ~0.4 1/s of damping that nothing supports; the controller is tuned to be stable without it. Decision for the project lead: keep it unused, or wire it in as an explicitly labelled assumption.
5. `QuadRollArchitecture.slx`: components placed in signal-flow order and connectors re-created so they route correctly; PNG re-exported (`reports/diagrams/QuadRollArchitecture.png`). Simulink comparison re-run afterwards and unchanged (overshoot 0 / 0 / 0.46 %, 2 % settling 2.14 / 1.10 / 0.54 s).

Test suite after changes: 24 / 24 passed.

## 3. Scenario results (v2 gains, 7 scenarios, 55 checks, all pass)

| Scenario (duration) | Key result | Independent first-principles check |
|---|---|---|
| hover from ground (30 s) | Climbs to 1 m, within ±2.6 cm from 10 s, final error 1 mm, zero lateral drift, tilt 0° | Steady thrust 3.4335 N = m g exactly; hover current 6.449 A = 4 × table current at hover command (0.427, 22 974 RPM) |
| motor_step, 0.1→0.6 at 1 s (3 s) | RPM rises with τ = 40 ms, final thrust 6.43 N total (T/W 1.87 at 60 %; 4.64 at 100 % on the 4S reference table), stays on the ground below hover command | 63.2 % rise = 0.040 s; final thrust = table value at 60 % to 0.01 %; vertical accel (T−W−c·v)/m = 5.280 vs sim 5.282 m/s² |
| roll_disturbance (+0.25 rad/s at 2 s, 10 s) | Peak roll 1.70°, recovered to 0.002°, peak horizontal excursion 5.6 cm, altitude undisturbed | First excursion direction positive (consistent with +ωx); peak is above the ideal-stopping lower bound ω₀²/(2α_max) = 0.005° (a loose bound) and below the 15° limit |
| pitch_disturbance | Identical to roll to 5 digits (axes are symmetric by construction) | As above |
| yaw_command (+20° at 2 s) | Settles at 19.97°, overshoot 0.69°, 2 % settling ≈ 1.5 s, no roll/pitch/altitude coupling (< 1e-6) | Peak yaw-rate command 0.698 rad/s = kp_att × 20° exactly |
| altitude_disturbance (−0.25 m/s at 2 s) | Dip 2.7 cm, recovers to 1.6 mm | No rigorous hand value: v₀/ωₙ with ωₙ ≈ 3.3 rad/s gives 7.6 cm as an upper-order estimate; the heavily damped loop dips less (2.7 cm). Weak check |
| combined_step (0.25, 0.25, 1.2 m, 15° yaw at 2 s) | Final error 1.2 cm, yaw 14.98°, max tilt 1.56° (limit 15°), no saturation, RPM transient ≈ +11 % on one rotor pair | Peak horizontal accel 0.32 m/s² ≪ g tan 15° = 2.63 m/s² |

**Two independent first-principles verifications of the plant and loop:**
- `analyze_open_loop_plant`: 12 entries of the numerically linearised A and B matrices (vz/rpm, drag, ∓g tilt coupling, ±arm·dT/drpm/I torque terms, kQ yaw term, −1/τ, ∂rpm/∂u) match hand-derived values to < 0.1 %.
- `analyze_linear_model`: hand-derived lateral model (mass, inertia, arm, dT/du only) vs numerical Jacobian of the implemented loop. Baseline v2: −1.0316 ± 0.6349j vs −1.0323 ± 0.6361j, and −1.5437 ± 3.8788j vs −1.5306 ± 3.8783j; slow pole −0.3249 vs −0.3248. The sub-percent residual is the one-sample controller delay and explicit-Euler integration.

## 4. Controller comparison on the full 6-DOF model

`reports/scenarios/controller_comparison_6dof.csv`; plots `poles_gain_sets.png`, `step_gain_sets.png`. (The 1-DOF Simulink roll comparison from the previous session is unchanged.)

| Set | Stable at nominal | Stable if motor lag ×3 | Stable inertia ×0.7 / ×1.3 | Combined-step 2 cm settle | Max tilt | Roll-kick settle (0.2°) |
|---|---|---|---|---|---|---|
| v1 original | **No** (+0.054) | No | No / No | did not settle (18 s) | 7.5° | did not settle |
| gentle | Yes | Yes | Yes / Yes | 4.8 s | 0.9° | 3.0 s |
| baseline v2 | Yes | Yes | Yes / Yes | 3.0 s | 1.6° | 2.1 s |
| aggressive | Yes | **No** (+0.26) | Yes / Yes | 2.1 s | 3.4° | 0.7 s |

Engineering reading: the trade is bandwidth against sensitivity to motor lag. The aggressive set is faster but loses stability if the real motor/ESC lag is three times the assumed 40 ms, and none of that lag is measured. Baseline v2 keeps stability margin to that uncertainty at the cost of a ~3 s position settle, which is adequate for the 30 s indoor hover criterion.

## 5. Observations that are not defects but matter

- `cfg.controller.inner_rate_hz/attitude_rate_hz/altitude_rate_hz` (250/50/50) are **not implemented**: the whole cascade runs every 2 ms step (500 Hz). Real flight controllers run the rate loop at the gyro rate and outer loops slower, which costs phase. Re-test when multi-rate is added.
- No sensor model, noise, delay, filtering or quantisation anywhere in the 6-DOF loop (the Simulink roll model has placeholders only). The D term and the 44 1/s altitude loop gain in v1 would have amplified noise; v2 reduces but does not eliminate this.
- Timestep: combined-step results change by < 0.3 % from dt = 4 ms to 0.5 ms (first-order Euler convergence). Acceptable.
- All "ground" and "pass" checks that hold by construction (quaternion norm, ground clamp, symmetric-axis zeros) are labelled as such in the CSVs and prove little.

## 6. Addendum 2026-12-20 (pilot-mode work): defect 6, heading-frame error in the position loop

While driving the model with a yaw stick, position hold became unstable at about 54 deg of heading (speed and tilt grew 0.08 to 0.2 m/s over 12 s). Cause: `controller_step` converted the ENU acceleration demand to roll/pitch as if the nose pointed east (`att_ref = [-a_north; -a_east]/g`), so at non-zero yaw the lateral feedback was rotated and became unstable. The v1/v2 scenario work missed it because the only yaw excursions were 15 to 20 deg, where the error is small. Fixed by rotating the demand into the heading frame (`a_fwd`, `a_right`) using the measured yaw; the mapping is bit-identical at zero yaw. After the fix the same manoeuvre settles to 0.000 m/s. Re-run: 24/24 tests, 55/55 scenario checks, 44/44 pilot checks. Results of `yaw_command` and `combined_step` shifted slightly (more correct). The v1-v2 conclusions in section 4 are unchanged except v1 maximum tilt (4.6 deg instead of 7.5 deg) because yaw coupling no longer inflates it.
