function [xn, a_spec_body, thrust_N, current_A] = plant_step_flat(x, u, dt)
%PLANT_STEP_FLAT Vector wrapper of ppdr.plant_step for the Simulink plant block.
% x (17x1) = [position_enu(3); velocity_enu(3); q_wxyz(4); omega_body(3); motor_rpm(4)]
% u (4x1)  = normalised motor commands [FL;FR;RR;RL]
% Outputs: next state (17x1), specific force in body FRD [m/s^2] (accelerometer
% truth: thrust+drag force over mass, gravity excluded), per-motor thrust [N],
% total battery current [A]. Configuration: base-workspace variable PPDR_CFG if it
% exists, otherwise ppdr.default_config(). Called as an extrinsic function.
persistent cfg0
try
    cfg = evalin('base','PPDR_CFG');
catch
    if isempty(cfg0), cfg0 = ppdr.default_config(); end
    cfg = cfg0;
end
st = struct('position_m',x(1:3),'velocity_mps',x(4:6),'q_wxyz',x(7:10), ...
    'omega_body_radps',x(11:13),'motor_rpm',x(14:17));
[sn, info] = ppdr.plant_step(st, u(:), cfg, dt);
xn = [sn.position_m; sn.velocity_mps; sn.q_wxyz; sn.omega_body_radps; sn.motor_rpm];
a_spec_body = (info.loads.force_thrust_body_N + info.loads.force_drag_body_N)/cfg.vehicle.mass_kg;
thrust_N = info.motor.thrust_N(:); current_A = info.motor.total_current_A;
end
