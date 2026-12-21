# Simulation parameters to update when the aircraft is assembled (2026-12-21)

Project lead decision: no further simulation work now; record what must be updated once hardware exists and control tuning starts. Simulation results are not aircraft evidence (SW-005). Current default config is unchanged (350 g baseline); a candidate re-baseline exists in `Simulation/MATLAB/+ppdr/config_lw_rebaseline.m` (see `reports/simulation_rebaseline_2026-12-21.md`).

| Parameter | Current assumption | Replace with | How |
|---|---|---|---|
| Mass $m$ | 350 g (default); 139.5-239.8 g scenarios | Weighed all-up mass with battery, props, fasteners, wires | Scale |
| Inertia $I_{xx}, I_{yy}, I_{zz}$ | 0.0005 / 0.0005 / 0.0008 kg m$^2$ (default); about 0.00017-0.00044 estimated from CAD | Measured, or CAD with real masses and wire/fastener positions | Bifilar pendulum or CAD |
| CG height, battery offset | CAD CG about 34 mm below rotor plane | Measured CG | Balance test |
| Arm radius | 64 mm (default); CAD 66.04 mm | Measured motor-to-centre distance | Calipers |
| Thrust vs throttle and voltage | Two unverified estimates differing up to 1.8x | Thrust-stand curve for this motor and prop at the battery voltage | Thrust stand |
| Torque coefficient, rotor inertia, motor time constant | Placeholders | Stand data or ESC/motor step response | Stand |
| Battery sag and internal resistance | Not modelled accurately | Measured at load | Logging |
| ESC/motor limits, throttle mapping, motor direction map | Assumed | Props-off motor map; Betaflight settings | Bench |
| Sensor noise, IMU filter delays | Placeholders | Logged gyro/accel data, configured filters | Blackbox |
| Controller gains | Simulation gains | Re-tune on the aircraft with vendor firmware first; custom control only after staged readiness | Flight tests |
| Attitude reference for PERF-003 | Simulated truth | Independent reference with about 0.5 deg uncertainty | Instrumentation |
