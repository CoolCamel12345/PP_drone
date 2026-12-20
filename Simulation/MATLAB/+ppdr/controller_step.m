function [u_motor, cs, diag] = controller_step(reference, state, cs, cfg, dt_s)
%CONTROLLER_STEP Simulation-only cascaded altitude/attitude/rate PID.
% Inputs follow INTERFACES.md: position ENU, body FRD rates, scalar-first
% body-to-ENU q_wxyz; motor order FL,FR,RR,RL. Commands are [0,1].
c = cfg.controller;
if dt_s <= 0 || dt_s > cfg.simulation.dt_s + 1e-12
    error('PPDR:ControllerDt', 'dt_s must be positive and no larger than simulation dt.');
end
pos=state.position_m(:); vel=state.velocity_mps(:);
q=state.q_wxyz(:)/norm(state.q_wxyz); omega=state.omega_body_radps(:);
if isempty(cs), cs=struct(); end
if ~isfield(cs,'altitude'), cs.altitude=empty_pid_state(); end
if ~isfield(cs,'rate'), cs.rate=struct(); end
names={'roll','pitch','yaw'};
for k=1:3
    if ~isfield(cs.rate,names{k})
        cs.rate.(names{k})=empty_pid_state();
        cs.rate.(names{k}).prev_measurement=omega(k); % seed D; avoid startup kick
    end
end
% Convert body-to-ENU attitude to deviation from the level FRD-to-ENU
% orientation (180 deg about body X), then extract control Euler angles.
q_level=[0;1;0;0];
q_rel=quat_multiply([q_level(1);-q_level(2:4)],q);
[roll,pitch,yaw]=quat_to_euler_zyx(q_rel); att=[roll;pitch;yaw];

% Reference extensions (all optional; absent fields give the original behaviour):
%   reference.throttle_mode   'altitude' (default) | 'manual'
%   reference.collective_cmd  manual collective [0,1] (throttle_mode 'manual')
%   reference.horizontal_mode 'position' (default) | 'velocity' | 'angle'
%   reference.velocity_cmd_enu [vx;vy] m/s (horizontal_mode 'velocity')
%   reference.attitude_cmd_rad [roll;pitch] rad (horizontal_mode 'angle')
%   reference.tilt_limit_rad  overrides cfg.controller.max_tilt_rad
% Altitude PID -> collective around an assumed hover command.
ze=reference.position_m(3)-pos(3);
if isfield(reference,'throttle_mode') && strcmp(reference.throttle_mode,'manual')
    collective=clamp(reference.collective_cmd,c.command_min,c.command_max);
    altParts=struct('P',0,'I',0,'D',0,'out',0);
else
    [alt,cs.altitude,altParts]=pid_altitude(c.altitude,ze,vel(3),cs.altitude,dt_s);
    collective=clamp(c.hover_command+alt,c.command_min,c.command_max);
end
tiltLimit=c.max_tilt_rad;
if isfield(reference,'tilt_limit_rad'), tiltLimit=reference.tilt_limit_rad; end
hmode='position';
if isfield(reference,'horizontal_mode'), hmode=reference.horizontal_mode; end

% Position P-D -> small-angle tilt setpoints (ENU x east, y north).
pe=reference.position_m(:)-pos;
switch hmode
    case 'velocity'
        % Velocity command: accel = kv*(v_cmd - v). Same tilt mapping and limits.
        accxy=c.velocity_kp.*(reference.velocity_cmd_enu(:)-vel(1:2));
    otherwise
        accxy=c.position_kp.*pe(1:2)-c.position_kd.*vel(1:2);
end
accxy=min(max(accxy,-c.max_horizontal_accel_mps2),c.max_horizontal_accel_mps2);
% Level FRD body: body right = ENU -Y (south), so +roll (right wing down) tilts
% thrust toward -Y; a +Y (north) acceleration therefore needs NEGATIVE roll.
% +pitch (nose up) tilts thrust aft (-X), so +X acceleration needs negative pitch.
% Rotate the ENU acceleration demand into the vehicle HEADING frame before it
% becomes roll/pitch (fixed 2026-12-20: it was applied as if heading were 0, which
% destabilised position hold at large yaw). Identical to the old mapping at yaw 0.
psi=att(3);
a_fwd=accxy(1)*cos(psi)-accxy(2)*sin(psi);      % along the nose (level FRD, ENU)
a_rgt=-accxy(1)*sin(psi)-accxy(2)*cos(psi);     % toward the right wing
att_ref=[a_rgt/cfg.env.gravity_mps2; -a_fwd/cfg.env.gravity_mps2; reference.yaw_rad];
if strcmp(hmode,'angle')
    att_ref(1:2)=reference.attitude_cmd_rad(:);   % pilot angle command (stick -> angle)
end
att_ref(1:2)=min(max(att_ref(1:2),-tiltLimit),tiltLimit);
ae=att_ref-att; ae(3)=atan2(sin(ae(3)),cos(ae(3)));
rate_ref=[c.attitude_roll.kp*ae(1); c.attitude_pitch.kp*ae(2); c.attitude_yaw.kp*ae(3)];
rate_ref=min(max(rate_ref,-c.max_rate_radps),c.max_rate_radps);

% Rate PID derivative is on measured body rate to avoid setpoint kick.
re=rate_ref-omega; gs={c.rate_roll,c.rate_pitch,c.rate_yaw};
effort=zeros(3,1); rateP=zeros(3,1); rateI=zeros(3,1); rateD=zeros(3,1);
for k=1:3
    [effort(k),cs.rate.(names{k}),pp]=pid(gs{k},re(k),omega(k),cs.rate.(names{k}),dt_s);
    rateP(k)=pp.P; rateI(k)=pp.I; rateD(k)=pp.D;
end
% Mixer columns are collective, normalized roll, pitch, yaw.
u_raw=c.mixer_matrix*[collective;effort];
u_motor=min(max(u_raw,c.command_min),c.command_max);

% Back-calculate integrator after actuator saturation using mixer residual.
% Use a bounded correction to each rate loop; collective PI is separately
% bounded and not coupled into this first educational implementation.
if isfield(cs,'rate')
    for k=1:3
        if any(abs(u_motor-u_raw)>1e-12) && gs{k}.ki~=0
            cs.rate.(names{k}).integral=cs.rate.(names{k}).integral - ...
                c.antiwindup_gain*re(k)*dt_s;
            cs.rate.(names{k}).integral=min(max(cs.rate.(names{k}).integral, ...
                -gs{k}.integral_limit),gs{k}.integral_limit);
        end
    end
end
diag=struct('attitude_rad',att,'attitude_ref_rad',att_ref,'rate_ref_radps',rate_ref, ...
    'rate_error_radps',re,'collective',collective,'rate_effort',effort, ...
    'u_raw',u_raw,'position_error_m',pe,'accel_xy_command_mps2',accxy, ...
    'attitude_error_rad',ae,'rate_P',rateP,'rate_I',rateI,'rate_D',rateD, ...
    'alt_P',altParts.P,'alt_I',altParts.I,'alt_D',altParts.D,'altitude_error_m',ze, ...
    'tilt_limit_rad',tiltLimit,'horizontal_mode',hmode);
end

function [y,s,parts]=pid(g,e,measured_rate,s,dt)
if isempty(s) || ~isfield(s,'integral')
    s=empty_pid_state(); s.prev_measurement=measured_rate;
end
s.integral=min(max(s.integral+e*dt,-g.integral_limit),g.integral_limit);
% Rate-loop D term: derivative of measured body rate, avoiding setpoint kick.
d_raw=-(measured_rate-s.prev_measurement)/dt;
alpha=exp(-dt/max(g.derivative_tau_s,eps));
s.derivative_filt=alpha*s.derivative_filt+(1-alpha)*d_raw;
y=g.kp*e+g.ki*s.integral+g.kd*s.derivative_filt;
parts=struct('P',g.kp*e,'I',g.ki*s.integral,'D',g.kd*s.derivative_filt,'out',y); % unclamped terms
y=min(max(y,-g.output_limit),g.output_limit);
s.prev_measurement=measured_rate;
end
function [y,s,parts]=pid_altitude(g,e,vertical_velocity,s,dt)
% Altitude D damping is simply negative measured vertical velocity (ENU +Z).
% Seed history on first call; no differentiation of velocity is needed here.
if isempty(s) || ~isfield(s,'integral'), s=empty_pid_state(); end
s.integral=min(max(s.integral+e*dt,-g.integral_limit),g.integral_limit);
alpha=exp(-dt/max(g.derivative_tau_s,eps));
damp=alpha*s.derivative_filt+(1-alpha)*(-vertical_velocity);
s.derivative_filt=damp;
y=g.kp*e+g.ki*s.integral+g.kd*damp;
parts=struct('P',g.kp*e,'I',g.ki*s.integral,'D',g.kd*damp,'out',y); % unclamped terms
y=min(max(y,-g.output_limit),g.output_limit);
s.prev_measurement=vertical_velocity;
end
function s=empty_pid_state()
s=struct('integral',0,'derivative_filt',0,'prev_measurement',0);
end

function [r,p,y]=quat_to_euler_zyx(q)
w=q(1); x=q(2); yy=q(3); z=q(4);
r=atan2(2*(w*x+yy*z),1-2*(x*x+yy*yy));
t=2*(w*yy-z*x); p=asin(min(max(t,-1),1));
y=atan2(2*(w*z+x*yy),1-2*(yy*yy+z*z));
end
function q=quat_multiply(a,b)
q=[a(1)*b(1)-dot(a(2:4),b(2:4)); ...
    a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
end
function y=clamp(x,lo,hi), y=min(max(x,lo),hi); end
