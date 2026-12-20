function P = params_quad()
%PARAMS_QUAD Labelled parameters for the roll-attitude loop (SI units).
% Every value carries a status tag:
%   BOM          - taken from repository candidate hardware (BOM.md), unverified
%   REF-DATA     - derived from Simulation/MATLAB/data/propulsion_reference_4s.csv
%                  (1606 3900KV + Gemfan 3016-3 + 4S, NOT the 3S/1404 candidate)
%   PLACEHOLDER  - invented starting value; replace with a measurement
% Simulation only. Nothing here is validated against the aircraft.

%% Airframe (roll axis)
P.mass_kg          = 0.350;   % BOM / early estimate                 [PLACEHOLDER]
P.arm_m            = 0.064;   % centre-to-motor distance, CAD Rev A  [PLACEHOLDER]
P.Jxx_kgm2         = 5e-4;    % roll inertia, unmeasured             [PLACEHOLDER]
P.lever_m          = P.arm_m/sqrt(2);  % motor y-offset from roll axis (X layout)

%% Propulsion: thrust vs normalised throttle near hover
% Hover thrust per motor, then local slope of the reference table.
P.g_mps2           = 9.81;
P.T_hover_N        = P.mass_kg*P.g_mps2/4;
tbl  = readmatrix(fullfile(fileparts(fileparts(mfilename('fullpath'))), ...
        'MATLAB','data','propulsion_reference_4s.csv'));
thr  = tbl(:,1)/100;                 % throttle, 0..1
Tn   = tbl(:,3)*9.80665/1000;        % gram-force -> N
P.u_hover          = interp1(Tn,thr,P.T_hover_N);              % [REF-DATA]
du = 0.05;
P.K_T_Npu          = (interp1(thr,Tn,P.u_hover+du) - ...
                      interp1(thr,Tn,P.u_hover-du))/(2*du);    % [REF-DATA] N per unit throttle
P.tau_motor_s      = 0.040;   % motor+prop thrust lag                [PLACEHOLDER]

%% Roll torque gain
% Roll mix: motors on one side +d, other side -d. Torque = sum(y_i*dT_i)
% = 4 * lever * K_T * d  (all four contribute with the same sign).
P.K_tau_Nm_per_u   = 4*P.lever_m*P.K_T_Npu;          % N*m per unit roll effort
P.K_alpha_radps2_per_u = P.K_tau_Nm_per_u/P.Jxx_kgm2; % rad/s^2 per unit effort

%% Sensing
P.tau_gyro_s       = 0.005;   % gyro + filter lag                    [PLACEHOLDER]
P.tau_angle_s      = 0.010;   % attitude estimate lag                [PLACEHOLDER]

%% Limits
P.u_effort_max     = 0.25;    % roll effort limit, fraction of throttle [PLACEHOLDER]

%% Controller sets (rate PI inside, angle P outside). Units:
%   Kp_rate [unit effort per rad/s], Ki_rate [unit effort per rad], K_angle [1/s]
% Chosen from a grid search on the linear model (min damping, 2% settling);
% PI zero Ki/Kp = 1 rad/s sits well below the angle-loop crossover.
P.ctrl.baseline    = struct('name','Baseline',   'Kp_rate',0.0080,'Ki_rate',0.0080,'K_angle',3);
P.ctrl.aggressive  = struct('name','Aggressive', 'Kp_rate',0.0150,'Ki_rate',0.0150,'K_angle',6);
P.ctrl.gentle      = struct('name','Gentle',     'Kp_rate',0.0050,'Ki_rate',0.0050,'K_angle',2);
end
