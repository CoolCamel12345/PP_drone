function M = roll_loop_models(P, c)
%ROLL_LOOP_MODELS Linear roll-loop models (Control System Toolbox).
%   M = roll_loop_models(P, c) returns state-space plant and closed loop.
%
% Plant states x = [phi (rad); p (rad/s); F (-)]
%   phi_dot = p
%   p_dot   = K_alpha * F          K_alpha = P.K_alpha_radps2_per_u
%   F_dot   = (u - F)/tau_motor    F = lagged roll effort delivered by the motors
% Input u = commanded roll effort (unit throttle differential), outputs phi, p.
%
% Controller (inputs phi_ref, measured phi_m, p_m):
%   p_ref = K_angle*(phi_ref - phi_m)
%   u     = Kp_rate*(p_ref - p_m) + Ki_rate * integral(p_ref - p_m)
% Sensors: phi_m = phi/(tau_angle s+1), p_m = p/(tau_gyro s+1).

a = P.K_alpha_radps2_per_u;  tm = P.tau_motor_s;
A = [0 1 0; 0 0 a; 0 0 -1/tm];  B = [0;0;1/tm];  C = eye(3); D = zeros(3,1);
plant = ss(A,B,C,D,'StateName',{'phi_rad','p_radps','F_effort'}, ...
    'InputName','u_effort','OutputName',{'phi','p','F'});

% Sensor filters
Sphi = tf(1,[P.tau_angle_s 1]);  Sp = tf(1,[P.tau_gyro_s 1]);

% Controller as ss with inputs [phi_ref; phi_m; p_m], output u
Pa = ss(c.K_angle);
Cr = pid(c.Kp_rate, c.Ki_rate);              % PI on rate error
% u = Cr * (K_angle*(phi_ref-phi_m) - p_m)
ctrl = Cr*[c.K_angle, -c.K_angle, -1];
ctrl.InputName  = {'phi_ref','phi_m','p_m'};  ctrl.OutputName = 'u_effort';

Sens = blkdiag(Sphi, Sp); Sens.InputName={'phi','p'}; Sens.OutputName={'phi_m','p_m'};
plant_io = plant(1:2,:);                       % keep phi, p outputs
plant_io.InputName='u_effort'; plant_io.OutputName={'phi','p'};
cl = connect(plant_io, Sens, ctrl, 'phi_ref', {'phi','p','u_effort'});

M.plant = plant; M.closed_loop = cl; M.controller = ctrl; M.sensors = Sens;
M.poles_open = pole(plant);
M.poles_closed = pole(cl);
% Rate (inner) loop alone for the root-locus view: L(s) = Kp*Ka/(s (tm s+1)(tg s+1))
M.rate_loop_L = tf(a,conv([1 0],conv([tm 1],[P.tau_gyro_s 1])));
end
