function [state_next, info] = plant_step(state, u, cfg, dt)
%PLANT_STEP One step of the plant: motor/propeller model + 6-DOF rigid body.
% u: 4x1 normalised motor commands [FL;FR;RR;RL] in [0,1].
% This is the ONLY place the physics is advanced. ppdr.sim_step (MATLAB
% simulator, app, scenarios) and the Simulink closed-loop plant block both call
% it, so there is a single physics model. Explicit Euler, quaternion renormalised,
% minimal flat ground plane (z>=0, no friction/bounce).
motor = ppdr.propulsion(u, state.motor_rpm, cfg.simulation.battery_voltage_V, cfg, dt);
[deriv, loads] = ppdr.rigid_body_rhs(state, motor.thrust_N, cfg);
deriv.motor_rpm = motor.motor_rpm_dot;
s = state;
s.position_m = s.position_m + deriv.position_m*dt;
s.velocity_mps = s.velocity_mps + deriv.velocity_mps*dt;
s.q_wxyz = s.q_wxyz + deriv.q_wxyz*dt; s.q_wxyz = s.q_wxyz/norm(s.q_wxyz);
s.omega_body_radps = s.omega_body_radps + deriv.omega_body_radps*dt;
s.motor_rpm = s.motor_rpm + deriv.motor_rpm*dt;
if s.position_m(3) < 0
    s.position_m(3) = 0;
    if s.velocity_mps(3) < 0, s.velocity_mps(3) = 0; end
end
state_next = s; info = struct('motor',motor,'loads',loads);
end
