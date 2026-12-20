# MATLAB Simulation Interfaces — PP Drone

**Status:** Initial integration contract for simulation components

## Scope and units

The first model is educational and simulation-only. Use SI units internally: meters, seconds, kilograms, newtons, amperes, volts, radians, and rad/s. Convert rpm only at data/log boundaries. No code in this directory may command physical hardware.

The brief's supplied propulsion data is a measured reference case for one 1606 3900 KV motor, one Gemfan Hurricane 3016-3 propeller, and 4S at 14.8 V nominal. It is distinct from the current aircraft candidate (1404 3000 KV, 3S); never label it aircraft validation. Only interpolate within measured command/RPM domain unless a function explicitly documents a separate extrapolation mode.

## Coordinate and vehicle conventions

- Inertial frame: right-handed ENU; +X east/forward reference, +Y north/right reference, +Z up.
- Body frame: right-handed FRD; +X nose/forward, +Y right wing, +Z down.
- Position and velocity are expressed in ENU.
- Attitude uses a scalar-first quaternion `q_wxyz` that rotates body vectors into ENU. Normalize it after numerical integration; document sign/order in every API.
- For these frame definitions, the level body-to-ENU attitude is `[0;1;0;0]` (180° rotation about body X); `[1;0;0;0]` is not level. The controller maps attitude to this level-relative convention before computing Euler errors.
- Body angular velocity is `[p;q;r]` in rad/s.
- Motor order is 1 front-left, 2 front-right, 3 rear-right, 4 rear-left. Motor positions in body frame are `[+a,-a,0]`, `[+a,+a,0]`, `[-a,+a,0]`, `[-a,-a,0]`, where `a = arm_length/sqrt(2)` for a square X layout and `arm_length` is center-to-motor distance.
- Each rotor thrust acts in body `-Z`. Rotor reaction torque signs must be explicitly declared in the config and checked with independent hand calculations; do not infer them from UI motor labels.

## Shared config and data shapes

`ppdr.default_config()` returns nested structs for `env`, `vehicle`, `geometry`, `propulsion`, `motor_dynamics`, `controller`, and `simulation`. Assumed values and source status must be comments/fields in this config.

State struct fields:

```matlab
state.position_m       % 3x1 ENU position
state.velocity_mps     % 3x1 ENU velocity
state.q_wxyz           % 4x1 body-to-ENU unit quaternion
state.omega_body_radps % 3x1 body angular velocity
state.motor_rpm        % 4x1 mechanical rotor RPM, motor order above
```

Motor command `u_motor` is a 4x1 normalized vector in [0,1], in motor order above. Simulation logs use a scalar time vector plus N-by-Nx arrays for channels; publish a `results` struct with `time_s`, state histories, commands, per-motor RPM/thrust/current, voltage estimate, and derived Euler angles (rad, explicitly named).

## Component APIs

- Propulsion: `ppdr.propulsion(command, motor_rpm, battery_voltage_V, cfg, dt_s)` returns target RPM, next RPM, motor RPM rate (rpm/s), thrust per motor (N), current per motor (A), electrical power (W), and data-domain flags. The empirical lookup is evaluated at the exact-lag-updated next RPM. Use the RPM rate to update motor state.
- Dynamics: `ppdr.rigid_body_rhs(state, motor_thrust_N, cfg)` returns state derivative and documented force/moment breakdown.
- Controller: `ppdr.controller_step(reference, state, controller_state, cfg, dt_s)` returns saturated `u_motor` and updated controller state. Controller must not own/modify physics.
- Visualization: receives only completed `results` and config; no physics or controller calculations.

If an implementation requires a different API, notify the lead and update this contract before parallel modules depend on it.
