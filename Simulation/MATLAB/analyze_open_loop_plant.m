function out = analyze_open_loop_plant(cfg, doPrint)
%ANALYZE_OPEN_LOOP_PLANT State-space (A,B) of the 6-DOF plant at hover and checks.
% x = [pos(3) vel(3) dtheta(3) omega(3) rpm(4)]  (16 states, ENU / FRD level-relative
% small angles [roll pitch yaw]), u = 4 motor commands [FL FR RR RL].
% A,B are numerical Jacobians of the SAME functions the simulator uses
% (rigid_body_rhs, propulsion); entries are then compared with hand-derived values
% from mass, gravity, arm, inertia and the table slopes. Simulation only.
if nargin<1 || isempty(cfg), cfg = ppdr.default_config(); end
if nargin<2, doPrint = true; end
u0 = cfg.controller.hover_command*ones(4,1);
rpm0 = interp1([0;cfg.propulsion.throttle_percent(:)/100],[0;cfg.propulsion.rpm(:)],u0(1));
x0 = [0;0;1; 0;0;0; 0;0;0; 0;0;0; rpm0*ones(4,1)];
f0 = fcont(x0,u0,cfg); n=16; m=4;
A = zeros(n); B = zeros(n,m);
for j=1:n, h=1e-6*max(1,abs(x0(j))); if j>=13, h=1e-3; end
    xp=x0; xm=x0; xp(j)=xp(j)+h; xm(j)=xm(j)-h; A(:,j)=(fcont(xp,u0,cfg)-fcont(xm,u0,cfg))/(2*h); end
for j=1:m, h=1e-4; up=u0; um=u0; up(j)=up(j)+h; um(j)=um(j)-h; B(:,j)=(fcont(x0,up,cfg)-fcont(x0,um,cfg))/(2*h); end
out.A=A; out.B=B; out.x0=x0; out.u0=u0; out.residual=norm(f0);
out.poles=eig(A);
T = diag([ones(12,1); (1/rpm0)*ones(4,1)]);   % scale rpm states to O(1) before the rank test
Bs = T*B/1e6; As = T*A/T; Cm = ctrb_(As,Bs); out.ctrb_rank = rank(Cm);
% ---- hand-derived expectations ----
mass=cfg.vehicle.mass_kg; g=cfg.env.gravity_mps2; I=cfg.vehicle.inertia_kgm2; a=cfg.geometry.arm_length_m/sqrt(2);
tau=cfg.motor_dynamics.tau_s; cdr=cfg.vehicle.linear_drag_N_per_mps; kQ=cfg.propulsion.yaw_moment_coefficient_m;
spin=cfg.geometry.rotor_spin_sign(:);
rpmg = interp1([0;cfg.propulsion.throttle_percent(:)/100],[0;cfg.propulsion.rpm(:)],u0(1)+1e-4) - ...
       interp1([0;cfg.propulsion.throttle_percent(:)/100],[0;cfg.propulsion.rpm(:)],u0(1)-1e-4);
drpm_du = rpmg/2e-4;                                   % rpm per unit command
dT_drpm = (interp1([0;cfg.propulsion.rpm(:)],[0;cfg.propulsion.thrust_N(:)],rpm0+1)- ...
           interp1([0;cfg.propulsion.rpm(:)],[0;cfg.propulsion.thrust_N(:)],rpm0-1))/2;
chk = cell(0,4);
chk = addrow(chk,'d(vz)/d(rpm_i) = (dT/drpm)/m',dT_drpm/mass,A(6,13));
chk = addrow(chk,'d(vz)/d(vz) = -c_z/m',-cdr(3)/mass,A(6,6));
chk = addrow(chk,'d(vy)/d(roll) = -g (right wing down -> thrust toward -north)',-g,A(5,7));
chk = addrow(chk,'d(vx)/d(pitch) = -g (nose up -> thrust aft)',-g,A(4,8));
chk = addrow(chk,'d(p)/d(rpm_FL) = -y_FL*(dT/drpm)/Ixx = +a*dT/drpm/Ixx',a*dT_drpm/I(1,1),A(10,13));
chk = addrow(chk,'d(p)/d(rpm_FR) = -a*dT/drpm/Ixx',-a*dT_drpm/I(1,1),A(10,14));
chk = addrow(chk,'d(q)/d(rpm_FL) = +x_FL*(dT/drpm)/Iyy (x=+a)',a*dT_drpm/I(2,2),A(11,13));
chk = addrow(chk,'d(r)/d(rpm_FL) = -spin*kQ*(dT/drpm)/Izz',-spin(1)*kQ*dT_drpm/I(3,3),A(12,13));
chk = addrow(chk,'d(rpm)/d(rpm) = -1/tau',-1/tau,A(13,13));
chk = addrow(chk,'d(rpm)/d(u) = (drpm/du)/tau',drpm_du/tau,B(13,1));
chk = addrow(chk,'d(dtheta_roll)/d(p) = 1',1,A(7,10));
chk = addrow(chk,'hover residual |f(x0,u0)| ~ 0',0,out.residual);
out.checks = cell2table(chk,'VariableNames',{'check','expected','from_code','agree'});
if doPrint
    fprintf('Open-loop 13-state plant at hover: residual %.2e, controllability rank %d/16\n',out.residual,out.ctrb_rank);
    disp(out.checks);
    p = sort(out.poles); fprintf('Open-loop poles: '); fprintf('%+.3f%+.3fj  ',[real(p) imag(p)]'); fprintf('\n');
end
end
function xd = fcont(x,u,cfg)
qrel = [1;x(7:9)/2]; qrel = qrel/norm(qrel);
state = struct('position_m',x(1:3),'velocity_mps',x(4:6),'q_wxyz',qmul([0;1;0;0],qrel), ...
    'omega_body_radps',x(10:12),'motor_rpm',x(13:16));
dt = 1e-6;
m = ppdr.propulsion(u,state.motor_rpm,cfg.simulation.battery_voltage_V,cfg,dt);
[d,~] = ppdr.rigid_body_rhs(state,m.thrust_N,cfg);
qr = qmul([0;-1;0;0],state.q_wxyz); qrd = qmul([0;-1;0;0],d.q_wxyz);
% d(dtheta)/dt from d(qrel): dtheta = 2*vec/w  -> derivative at small angles
dth = 2*(qrd(2:4)*qr(1)-qr(2:4)*qrd(1))/qr(1)^2;
xd = [d.position_m; d.velocity_mps; dth; d.omega_body_radps; m.motor_rpm_dot];
end
function q = qmul(a,b)
q = [a(1)*b(1)-dot(a(2:4),b(2:4)); a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
end
function C = ctrb_(A,B)
n=size(A,1); C=B; for k=1:n-1, C=[C A^k*B]; end %#ok<AGROW>
end
function chk = addrow(chk,name,ex,got)
chk(end+1,:) = {name,ex,got,abs(ex-got)<=1e-3*max(1,abs(ex))+1e-6};
end
