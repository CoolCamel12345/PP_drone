function [meas, ss] = sensors_step(truth, ss, cfg, ~)
%SENSORS_STEP Modelled sensor measurements of the true (ideal) simulation state.
% truth: state struct (position_m, velocity_mps, q_wxyz, omega_body_radps, motor_rpm).
% meas : same fields, as the flight controller sees them.
% DEFAULT (cfg.sensors.enabled=false): meas == truth exactly (ideal sensors).
% When enabled: gyro white noise + constant bias, attitude-estimate noise,
% position/velocity noise, and a pure delay of cfg.sensors.delay_steps steps.
% ALL sensor parameters are placeholders (see default_config.m), not hardware data.
% motor_rpm is passed through (no tachometer/ESC telemetry model).
sc = cfg.sensors;
if ~sc.enabled
    meas = truth; return
end
if isempty(ss) || ~isfield(ss,'rs')
    ss = struct(); ss.rs = RandStream('mt19937ar','Seed',sc.seed);
    ss.gyro_bias = sc.gyro_bias_radps*randn(ss.rs,3,1);
    ss.buf = {};
end
rs = ss.rs;
m = truth;
m.omega_body_radps = truth.omega_body_radps(:) + ss.gyro_bias + sc.gyro_noise_radps*randn(rs,3,1);
d = sc.attitude_noise_rad*randn(rs,3,1);
q = truth.q_wxyz(:);
dq = [1; d/2];
m.q_wxyz = qmul(q,dq); m.q_wxyz = m.q_wxyz/norm(m.q_wxyz);
m.position_m = truth.position_m(:) + sc.position_noise_m*randn(rs,3,1);
m.velocity_mps = truth.velocity_mps(:) + sc.velocity_noise_mps*randn(rs,3,1);
D = max(0,round(sc.delay_steps));
if isempty(ss.buf), ss.buf = repmat({m},1,D+1); end
ss.buf = [ss.buf(2:end),{m}];
meas = ss.buf{1};
end
function q = qmul(a,b)
q = [a(1)*b(1)-dot(a(2:4),b(2:4)); a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
end
