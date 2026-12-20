function out = analyze_linear_model(cfg, doPrint)
%ANALYZE_LINEAR_MODEL Closed-loop poles of the IMPLEMENTED simulation at hover.
% Method A (no modelling assumptions beyond the code): numerically linearise
%   the exact one-step map x[k+1] = F(x[k]) (controller_step + propulsion +
%   rigid_body_rhs + explicit-Euler update, same order as run_demo) about the
%   hover equilibrium with central differences, then s = log(z)/dt.
% Method B (independent first-principles check): hand-derived continuous
%   lateral (roll/y) model built from mass, inertia, arm and dT/du only.
% Simulation only; every plant value is an assumption (default_config.m).
if nargin<1 || isempty(cfg), cfg = ppdr.default_config(); end
if nargin<2, doPrint = true; end
dt = cfg.simulation.dt_s;
% ---------- equilibrium ----------
u0 = cfg.controller.hover_command;
rpm0 = interp1([0;cfg.propulsion.throttle_percent(:)/100],[0;cfg.propulsion.rpm(:)],u0);
x0 = zeros(27,1); x0(3) = 1;            % position z = reference 1 m
x0(13:16) = rpm0;                        % motor rpm
% layout: 1:3 pos, 4:6 vel, 7:9 dtheta, 10:12 omega, 13:16 rpm,
%         17:18 alt [int, dfilt], 19:21 rate int, 22:24 rate dfilt, 25:27 rate prev meas
f0 = stepmap(x0,cfg);
resid = norm(f0-x0);
% ---------- Jacobian ----------
n = numel(x0); Ad = zeros(n);
for j=1:n
    h = 1e-5*max(1,abs(x0(j)));
    if j>=13 && j<=16, h = 1e-3*max(1,abs(x0(j))); end
    xp = x0; xm = x0; xp(j)=xp(j)+h; xm(j)=xm(j)-h;
    Ad(:,j) = (stepmap(xp,cfg)-stepmap(xm,cfg))/(2*h);
end
z = eig(Ad); s = log(z)/dt;
[~,ix] = sort(real(s),'descend'); s = s(ix); z = z(ix);
out.equilibrium_residual = resid; out.Ad = Ad; out.poles_s = s; out.poles_z = z;
out.max_real_s = max(real(s)); out.stable = all(abs(z)<1);
% ---------- independent analytic lateral model ----------
out.analytic = lateral_model(cfg);
if doPrint
    fprintf('Equilibrium residual |F(x0)-x0| = %.3g (should be ~0)\n',resid);
    fprintf('Implemented closed loop: %d states, max Re(s) = %+.4f 1/s  -> %s\n', ...
        n,out.max_real_s,ternary(out.stable,'STABLE','UNSTABLE'));
    k = min(10,numel(s));
    fprintf('Slowest/least-damped poles (s-plane):\n');
    for i=1:k, fprintf('  %+9.4f %+9.4fj   |s|=%7.3f  zeta=%6.3f\n',real(s(i)),imag(s(i)),abs(s(i)),-real(s(i))/abs(s(i))); end
    pa = out.analytic.poles;
    fprintf('Analytic lateral (roll/y) model poles, max Re = %+.4f:\n',max(real(pa)));
    [~,ia] = sort(real(pa),'descend'); pa = pa(ia);
    for i=1:min(6,numel(pa)), fprintf('  %+9.4f %+9.4fj\n',real(pa(i)),imag(pa(i))); end
end
end

% =====================================================================
function xn = stepmap(x,cfg)
dt = cfg.simulation.dt_s;
q_level = [0;1;0;0];
dth = x(7:9);
qrel = [1;dth/2]; qrel = qrel/norm(qrel);
q = qmul(q_level,qrel);
state = struct('position_m',x(1:3),'velocity_mps',x(4:6),'q_wxyz',q, ...
    'omega_body_radps',x(10:12),'motor_rpm',x(13:16));
cs.altitude = struct('integral',x(17),'derivative_filt',x(18),'prev_measurement',0);
names = {'roll','pitch','yaw'};
for k=1:3
    cs.rate.(names{k}) = struct('integral',x(18+k),'derivative_filt',x(21+k),'prev_measurement',x(24+k));
end
ref = struct('position_m',[0;0;1],'yaw_rad',0);
[u,cs,~] = ppdr.controller_step(ref,state,cs,cfg,dt);
m = ppdr.propulsion(u,state.motor_rpm,cfg.simulation.battery_voltage_V,cfg,dt);
[d,~] = ppdr.rigid_body_rhs(state,m.thrust_N,cfg);
pos = state.position_m + d.position_m*dt;
vel = state.velocity_mps + d.velocity_mps*dt;
qn = state.q_wxyz + d.q_wxyz*dt; qn = qn/norm(qn);
om = state.omega_body_radps + d.omega_body_radps*dt;
rpm = state.motor_rpm + (m.motor_rpm_dot)*dt;
qr = qmul([0;-1;0;0],qn); dthn = 2*qr(2:4)/qr(1);
xn = zeros(27,1);
xn(1:3)=pos; xn(4:6)=vel; xn(7:9)=dthn; xn(10:12)=om; xn(13:16)=rpm;
xn(17)=cs.altitude.integral; xn(18)=cs.altitude.derivative_filt;
for k=1:3
    xn(18+k)=cs.rate.(names{k}).integral; xn(21+k)=cs.rate.(names{k}).derivative_filt;
    xn(24+k)=cs.rate.(names{k}).prev_measurement;
end
end

function q = qmul(a,b)
q = [a(1)*b(1)-dot(a(2:4),b(2:4)); a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
end

function A = lateral_model(cfg)
% Hand-derived roll/east-west-axis model: [y vy phi p dT Irate w], small angles.
m = cfg.vehicle.mass_kg; g = cfg.env.gravity_mps2; I = cfg.vehicle.inertia_kgm2(1,1);
a = cfg.geometry.arm_length_m/sqrt(2); cd = cfg.vehicle.linear_drag_N_per_mps(2);
cw = 0;  % rigid_body_rhs does NOT apply cfg.vehicle.angular_damping_Nm_per_radps (found 2026-12-20); match the implemented code
tau = cfg.motor_dynamics.tau_s; tau = cfg.motor_dynamics.tau_s;
u0 = cfg.controller.hover_command; hh = 0.005;
pa = ppdr.propulsion((u0+hh)*ones(4,1),zeros(4,1),14.8,cfg,100*tau);
pb = ppdr.propulsion((u0-hh)*ones(4,1),zeros(4,1),14.8,cfg,100*tau);
kT = (pa.thrust_N(1)-pb.thrust_N(1))/(2*hh);        % N per unit command, one motor
c = cfg.controller; Kpp = c.position_kp(1); Kpd = c.position_kd(1);
Ka = c.attitude_roll.kp; r = c.rate_roll; td = r.derivative_tau_s;
% states x=[y vy phi p dT Ii w]; dT = per-motor differential thrust (lagged)
% accel cmd ay = Kpp*(0-y) - Kpd*vy ; phi_ref = -ay/g ; p_ref = Ka*(phi_ref-phi)
% e = p_ref - p ; effort = kp e + ki Ii + kd*df, Ii' = e, w' = (p-w)/td, df=-w'
%  dT' = (kT*effort - dT)/tau ; torque = 4 a dT ; p' = (4 a dT - cw p)/I
% y'' = -g phi - (cd/m) vy
sys_A = zeros(7);
% e = Ka*(-(-Kpp*y - Kpd*vy)/g - phi) - p = Ka*(Kpp*y+Kpd*vy)/g - Ka*phi - p
ey = [Ka*Kpp/g, Ka*Kpd/g, -Ka, -1, 0, 0, 0];
dfrow = -[0 0 0 1/td 0 0 -1/td];                     % df = -w' = -(p-w)/td
eff = r.kp*ey + r.ki*[0 0 0 0 0 1 0] + r.kd*dfrow;
sys_A(1,:) = [0 1 0 0 0 0 0];
sys_A(2,:) = [0 -cd/m -g 0 0 0 0];
sys_A(3,:) = [0 0 0 1 0 0 0];
sys_A(4,:) = [0 0 0 -cw/I 4*a/I 0 0];
sys_A(5,:) = (kT*eff - [0 0 0 0 1 0 0])/tau;
sys_A(6,:) = ey;
sys_A(7,:) = [0 0 0 1/td 0 0 -1/td];
A.A = sys_A; A.poles = eig(sys_A); A.kT_N_per_unit = kT;
end

function s = ternary(c,a,b), if c, s=a; else, s=b; end, end
