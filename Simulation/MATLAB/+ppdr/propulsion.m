function out = propulsion(command, motor_rpm, battery_voltage_V, cfg, dt_s)
%PROPULSION Reference empirical motor/prop interpolation and motor lag.
% Data are specifically for a tested 1606 3900 KV + Gemfan Hurricane
% 3016-3 propeller at 14.8 V. They do not validate the proposed PP Drone
% 1404 3000 KV / 3S hardware. No voltage scaling is applied.
%
% command: 4x1 normalized ESC command [0,1]. motor_rpm: 4x1 mechanical RPM.
% cfg.propulsion contains table fields throttle_percent, rpm, thrust_N,
% current_A and reference_voltage_V. cfg.motor_dynamics.tau_s is RPM lag.
% battery_voltage_V is reported for electrical power only; table current is
% empirical at the reference voltage. dt_s is retained for API consistency.

arguments
    command (:,1) double
    motor_rpm (:,1) double
    battery_voltage_V (1,1) double {mustBePositive}
    cfg struct
    dt_s (1,1) double {mustBeNonnegative}
end
if numel(command) ~= 4 || numel(motor_rpm) ~= 4
    error('ppdr:propulsion:MotorCount','command and motor_rpm must each have 4 elements.');
end
if any(command < 0 | command > 1) || any(motor_rpm < 0)
    error('ppdr:propulsion:InputRange','Commands must be in [0,1], RPM nonnegative.');
end
t = cfg.propulsion;
tau = cfg.motor_dynamics.tau_s;
if ~isscalar(tau) || tau <= 0, error('ppdr:propulsion:Tau','tau_s must be positive.'); end

cmd_pct = command .* 100;
rpm_data = t.rpm(:); thr_data = t.thrust_N(:); cur_data = t.current_A(:);
cmd_data = t.throttle_percent(:);
if any(cmd_pct > max(cmd_data))
    error('ppdr:propulsion:Extrapolation','Command exceeds measured 100%% data range.');
end
target = interp1([0;cmd_data],[0;rpm_data],cmd_pct,'linear');
% Exact first-order lag discretization; dt=0 leaves RPM unchanged.
alpha = 1-exp(-dt_s/tau);
rpm_next = motor_rpm + alpha.*(target-motor_rpm);
if any(rpm_next > max(rpm_data))
    error('ppdr:propulsion:RpmExtrapolation','RPM exceeds measured data range.');
end
thrust = interp1([0;rpm_data],[0;thr_data],rpm_next,'linear');
current = interp1([0;rpm_data],[0;cur_data],rpm_next,'linear');
out.target_rpm = target;
out.motor_rpm_dot = (rpm_next-motor_rpm) ./ max(dt_s,eps);
out.motor_rpm_next = rpm_next;
out.thrust_N = thrust;
out.current_A = current;
out.total_thrust_N = sum(thrust);
out.total_current_A = sum(current);
out.electrical_power_W = battery_voltage_V .* out.total_current_A;
out.reference_voltage_V = t.reference_voltage_V;
out.voltage_scaling_applied = false;
out.energy_increment_J = out.electrical_power_W .* dt_s;
out.in_measured_domain = true(4,1);
end
