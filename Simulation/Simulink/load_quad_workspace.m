function P = load_quad_workspace(ctrlName)
%LOAD_QUAD_WORKSPACE Put plant + controller parameters in the base workspace
%   for the System Composer / Simulink models. ctrlName: 'baseline' (default),
%   'aggressive' or 'gentle'. Returns the parameter struct P.
if nargin<1, ctrlName='baseline'; end
P = params_quad(); c = P.ctrl.(ctrlName);
v = struct('K_angle',c.K_angle,'Kp_rate',c.Kp_rate,'Ki_rate',c.Ki_rate, ...
    'u_effort_max',P.u_effort_max,'tau_motor_s',P.tau_motor_s, ...
    'K_alpha_radps2_per_u',P.K_alpha_radps2_per_u,'tau_gyro_s',P.tau_gyro_s, ...
    'tau_angle_s',P.tau_angle_s,'step_size_rad',deg2rad(10),'step_time_s',0.5);
f = fieldnames(v);
for k=1:numel(f), assignin('base',f{k},v.(f{k})); end
end
