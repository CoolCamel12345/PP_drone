# Rigid-Body RHS Self-Review

- **Force sign:** Rotor thrust is along FRD body `-Z`. At level attitude, its ENU contribution is upward. Gravity is ENU `-Z`; equal total rotor thrust and weight yield zero vertical acceleration.
- **Arm-moment signs:** `r × [0,0,-T] = [-yT, xT, 0]`. Front-left and front-right differential thrust therefore produce opposite roll contributions; front/rear differential thrust produces pitch.
- **Yaw assumption:** `geometry.rotor_spin_sign` defines rotor angular momentum along body +Z as positive. Airframe reaction torque is `-spin_sign * kQ * thrust` along body Z. This is a declared convention, not mapped to firmware direction labels. The coefficient must be estimated or measured.
- **Attitude:** Scalar-first Hamilton quaternion maps body vectors actively into ENU. Quaternion derivative uses body angular velocity; the integrator must normalize the quaternion after each step.
- **Drag:** Linear velocity-proportional body-axis drag is a deliberately simple assumed model, configured by `vehicle.linear_drag_N_per_mps`; it excludes rotor wash and aerodynamic coupling.
- **Motor states:** `derivative.motor_rpm` is zero by design; the integrated simulator inserts `propulsion.motor_rpm_dot` after this rigid-body RHS call.
- **Verification limitation:** Hand checks only. MATLAB/Octave runtime is unavailable in the current environment, so this function has not been executed.
