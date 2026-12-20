function cfg = default_config()
%DEFAULT_CONFIG Central preliminary assumptions for PP Drone simulation.
% Simulation-only starting point. Replace assumptions with measured aircraft
% properties and matched propulsion data before treating predictions as useful.

cfg.env.gravity_mps2 = 9.81;                    % Assumed standard gravity
cfg.env.air_density_kgpm3 = 1.225;             % User-specified sea-level value
cfg.env.world_frame = 'ENU';
cfg.env.body_frame = 'FRD';

cfg.vehicle.mass_kg = 0.350;                    % User brief provisional mass
cfg.vehicle.inertia_kgm2 = diag([5e-4,5e-4,8e-4]); % Assumed, unmeasured
cfg.vehicle.linear_drag_N_per_mps = [0.08;0.08;0.12]; % Assumed isotropic-ish
% Aerodynamic angular damping is deliberately NOT modelled (DD-014: simplicity; conservative for stability). The former unused parameter was removed.
cfg.vehicle.center_of_gravity_body_m = [0;0;0];

cfg.geometry.arm_length_m = 0.064;              % Rev A center-to-motor estimate
cfg.geometry.prop_diameter_m = 0.0765;           % Gemfan 3016 nominal diameter
a = cfg.geometry.arm_length_m/sqrt(2);
% FRD body (x forward, y right), order FL,FR,RR,RL: FL(+a,-a) FR(+a,+a) RR(-a,+a) RL(-a,-a).
cfg.geometry.motor_positions_body_m = [a,a,-a,-a; -a,a,a,-a; 0,0,0,0];
cfg.geometry.motor_order = {'FL','FR','RR','RL'};
cfg.geometry.rotor_spin_sign = [1;-1;1;-1];     % Convention requires sign review

% Dataset is measured on 1606 3900KV + Gemfan 3016-3 at 4S/14.8 V.
% It is NOT measured on the proposed 1404 3000KV / 3S aircraft.
data = readmatrix(fullfile(fileparts(fileparts(mfilename('fullpath'))), ...
    'data','propulsion_reference_4s.csv'));
cfg.propulsion.throttle_percent = data(:,1);
cfg.propulsion.rpm = data(:,2);
cfg.propulsion.thrust_N = data(:,3) .* 9.80665 ./ 1000; % gram-force to N
cfg.propulsion.current_A = data(:,4);
cfg.propulsion.reference_voltage_V = 14.8;
cfg.propulsion.yaw_moment_coefficient_m = 0.006; % Assumed; measure/identify
cfg.propulsion.dataset_status = 'empirical reference: 1606 3900KV, 4S, 14.8 V';
cfg.propulsion.aircraft_hardware_validated = false;

cfg.motor_dynamics.tau_s = 0.04;                % Assumed first-order RPM lag

cfg.controller.inner_rate_hz = 250;
cfg.controller.attitude_rate_hz = 50;
cfg.controller.altitude_rate_hz = 50;
% Gains re-tuned 2026-12-20 (v2). The original v1 set (roll/pitch rate kp 0.0015,
% ki 0.0005, kd 2e-5; yaw rate kp 0.001, ki 0.0002) was found LINEARLY UNSTABLE
% in the lateral position loop (+0.05 1/s at 2.8 rad/s) and the yaw loop
% (+0.035 1/s at 0.5 rad/s); see reports/scenarios/ and DESIGN_DECISIONS.md.
% Still simulation-only assumptions, not hardware-validated values.
cfg.controller.rate_roll = struct('kp',0.004,'ki',0.0013,'kd',0.00005, ...
    'integral_limit',0.15,'derivative_tau_s',0.02,'output_limit',0.25);
cfg.controller.rate_pitch = cfg.controller.rate_roll;
% Yaw: the rate loop must be faster than the attitude loop it serves. Yaw torque
% authority is small (kQ=0.006), so rate kp is large in command-per-rad/s units.
cfg.controller.rate_yaw = struct('kp',0.04,'ki',0.02,'kd',0, ...
    'integral_limit',0.10,'derivative_tau_s',0.02,'output_limit',0.20);
cfg.controller.attitude_roll = struct('kp',4.0,'ki',0.0,'kd',0, ...
    'integral_limit',0.2,'derivative_tau_s',0.02,'output_limit',2.0);
cfg.controller.attitude_pitch = cfg.controller.attitude_roll;
cfg.controller.attitude_yaw = struct('kp',2.0,'ki',0.0,'kd',0, ...
    'integral_limit',0.2,'derivative_tau_s',0.02,'output_limit',1.0);
% Altitude v2 (2026-12-20). v1 (kp 0.4, ki 0.02, kd 1.0, D filter 0.05 s) put a
% velocity-feedback loop gain of 4*dT/du*kd/m ~ 44 1/s behind a 40 ms motor lag
% and 50 ms filter: 3% gain margin nominal, UNSTABLE if motor lag doubles (+0.95 1/s).
cfg.controller.altitude = struct('kp',0.25,'ki',0.04,'kd',0.20, ...
    'integral_limit',0.5,'derivative_tau_s',0.02,'output_limit',0.10);
cfg.controller.position_kp = [1.0;1.0];         % P-D accel command tuning starter
cfg.controller.position_kd = [1.4;1.4];
cfg.controller.max_horizontal_accel_mps2 = 2.0;
cfg.controller.velocity_kp = [1.5;1.5];          % velocity-command mode accel per m/s error [1/s]; simulation assumption
cfg.controller.max_tilt_rad = deg2rad(15);
cfg.controller.max_rate_radps = [3.0;3.0;2.0];
% Calibrate collective feed-forward against the configured reference curve.
% This is only an internal simulation trim, not a 3S aircraft prediction.
command_grid = linspace(0,max(cfg.propulsion.throttle_percent)/100,1001)';
rpm_grid = interp1([0;cfg.propulsion.throttle_percent(:)/100], ...
    [0;cfg.propulsion.rpm(:)],command_grid,'linear');
thrust_grid = interp1([0;cfg.propulsion.rpm(:)], ...
    [0;cfg.propulsion.thrust_N(:)],rpm_grid,'linear');
cfg.controller.hover_command = interp1(thrust_grid,command_grid, ...
    cfg.vehicle.mass_kg*cfg.env.gravity_mps2/4,'linear');
cfg.controller.antiwindup_gain = 0.5;
% Mixer produces [FL;FR;RR;RL]. Roll: -yT; pitch: xT; yaw:
% -spin_sign*Q. These signs are provisional and must be bench/log verified.
cfg.controller.mixer_matrix = [1, 1, 1,-1; ...
                               1,-1, 1, 1; ...
                               1,-1,-1,-1; ...
                               1, 1,-1, 1];
cfg.controller.command_min = 0;
cfg.controller.command_max = 1;
cfg.controller.motor_slew_limit_per_s = Inf;    % Placeholder, not validated

% Sensor model (used by ppdr.sensors_step). DEFAULT = IDEAL: measured == true state.
% With cfg.sensors.enabled = true the controller sees noisy/biased/delayed values.
% EVERY number below is a PLACEHOLDER chosen to be typical of small MEMS/flow
% sensors; none is measured on, or specified for, the PP Drone hardware.
cfg.sensors.enabled = false;
cfg.sensors.seed = 1;
cfg.sensors.gyro_noise_radps = 0.002;        % 1-sigma white noise  [PLACEHOLDER]
cfg.sensors.gyro_bias_radps = 0.002;         % 1-sigma constant bias per axis, drawn once [PLACEHOLDER]
cfg.sensors.attitude_noise_rad = 0.002;      % 1-sigma attitude-estimate error [PLACEHOLDER]
cfg.sensors.position_noise_m = 0.01;         % 1-sigma, baro/rangefinder/flow class [PLACEHOLDER]
cfg.sensors.velocity_noise_mps = 0.02;       % 1-sigma [PLACEHOLDER]
cfg.sensors.delay_steps = 1;                 % pure delay in sim steps (x dt) [PLACEHOLDER]
% Pilot (RC transmitter) command mapping. Pilot mode only; all adjustable in the app.
cfg.pilot.max_angle_rad = deg2rad(20);       % full roll/pitch stick -> attitude angle
cfg.pilot.max_velocity_mps = 1.5;            % full stick -> horizontal speed (velocity mode)
cfg.pilot.max_climb_mps = 1.0;               % full throttle stick -> climb rate (altitude mode)
cfg.pilot.max_yaw_rate_radps = deg2rad(90);  % full yaw stick -> heading rate
cfg.pilot.expo = 0.3;                        % 0 linear .. 1 cubic: stick shaping around centre
cfg.pilot.deadband = 0.03;                   % fraction of full stick
cfg.pilot.sensitivity = 1.0;                 % scales stick before limits
cfg.pilot.ground_idle_altitude_m = 0.03;     % at/below this with ref on ground -> motors idle
cfg.simulation.dt_s = 0.002;                    % 500 Hz numerical step
cfg.simulation.duration_s = 10;
cfg.simulation.initial_position_m = [0;0;0];
cfg.simulation.initial_velocity_mps = [0;0;0];
% At level, body FRD must be rotated 180 deg about X to align with ENU.
cfg.simulation.initial_q_wxyz = [0;1;0;0];
cfg.simulation.initial_omega_body_radps = [0;0;0];
cfg.simulation.initial_motor_rpm = zeros(4,1);
cfg.simulation.battery_voltage_V = 14.8;         % Reference propulsion case

end
