function T = telemetry_sample(out, cfg)
%TELEMETRY_SAMPLE Flatten one ppdr.sim_step output into labelled telemetry.
% Values prefixed *_true are the ideal internal simulation state; *_meas are what
% the modelled sensors give the controller (identical when sensors are ideal).
% Attitude is level-relative Euler [roll pitch yaw] in degrees (level = 0).
d2r = 180/pi; tr = out.truth; me = out.meas;
T.t_s = out.t; T.armed = out.armed;
T.pos_m = tr.position_m(:)'; T.vel_mps = tr.velocity_mps(:)';
T.pos_meas_m = me.position_m(:)'; T.vel_meas_mps = me.velocity_mps(:)';
T.euler_true_deg = euler(tr.q_wxyz)*d2r; T.euler_meas_deg = euler(me.q_wxyz)*d2r;
T.rates_true_dps = tr.omega_body_radps(:)'*d2r; T.rates_meas_dps = me.omega_body_radps(:)'*d2r;
T.u = out.u(:)'; T.rpm = tr.motor_rpm(:)'; T.thrust_N = out.motor.thrust_N(:)';
T.total_thrust_N = out.motor.total_thrust_N; T.current_A = out.motor.total_current_A;
T.battery_V = cfg.simulation.battery_voltage_V; T.power_W = out.motor.electrical_power_W;
T.energy_Wh = out.energy_J/3600;
T.weight_N = cfg.vehicle.mass_kg*cfg.env.gravity_mps2;
T.sat_any = any(out.u>=0.999) || (out.armed && any(out.u<=1e-3));
T.tilt_deg = tilt(tr.q_wxyz);
d = out.diag;
if isempty(d)
    nan3 = nan(1,3);
    T.att_ref_deg=nan3; T.att_err_deg=nan3; T.rate_ref_dps=nan3; T.rate_err_dps=nan3;
    T.P=nan3; T.I=nan3; T.D=nan3; T.alt=[NaN NaN NaN]; T.alt_err_m=NaN; T.collective=NaN;
    T.hmode=''; T.u_raw=nan(1,4);
else
    T.att_ref_deg = d.attitude_ref_rad(:)'*d2r;
    T.att_err_deg = d.attitude_error_rad(:)'*d2r;
    T.rate_ref_dps = d.rate_ref_radps(:)'*d2r; T.rate_err_dps = d.rate_error_radps(:)'*d2r;
    T.P = d.rate_P(:)'; T.I = d.rate_I(:)'; T.D = d.rate_D(:)';
    T.alt = [d.alt_P d.alt_I d.alt_D]; T.alt_err_m = d.altitude_error_m;
    T.collective = d.collective; T.hmode = d.horizontal_mode; T.u_raw = d.u_raw(:)';
end
T.ref_pos_m = out.reference.position_m(:)'; T.ref_yaw_deg = out.reference.yaw_rad*d2r;
end
function e = euler(q)
qr = qmul([0;-1;0;0],q(:)); w=qr(1); x=qr(2); y=qr(3); z=qr(4);
e = [atan2(2*(w*x+y*z),1-2*(x*x+y*y)), asin(max(-1,min(1,2*(w*y-z*x)))), atan2(2*(w*z+x*y),1-2*(y*y+z*z))];
end
function a = tilt(q)
qr = qmul([0;-1;0;0],q(:)); w=qr(1); x=qr(2); y=qr(3);
c = 1-2*(x*x+y*y);   % body-z vs level-z alignment
a = acosd(max(-1,min(1,c)));
end
function q = qmul(a,b)
q = [a(1)*b(1)-dot(a(2:4),b(2:4)); a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
end
