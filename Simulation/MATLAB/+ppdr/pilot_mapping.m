function [ref, ps, info] = pilot_mapping(pilot, ps, meas, cfg, dt, armed)
%PILOT_MAPPING RC transmitter sticks -> flight-controller REFERENCES.
% The pilot never sets position or attitude of the vehicle. Sticks only create
% references that ppdr.controller_step tracks through its cascaded PIDs.
%
% pilot fields (sticks normalised to [-1,1] except manual throttle [0,1]):
%   throttle, roll, pitch, yaw, armed
%   flight_mode   'angle'    roll/pitch stick -> attitude angle reference
%                 'velocity' roll/pitch stick -> horizontal velocity reference in
%                            the heading frame; releasing brakes, then holds position
%   throttle_mode 'altitude' throttle stick -> climb-rate -> altitude reference
%                            (centre = hold altitude; low + on ground = motors idle)
%                 'manual'   throttle stick -> collective command directly (0..1)
% Mode-2 conventions: roll stick right -> roll right; pitch stick forward ->
% nose down (negative pitch in FRD); yaw stick right -> clockwise from above.
% cfg.pilot holds sensitivity, expo, deadband and limits (live-adjustable).
pc = cfg.pilot;
g = cfg.env.gravity_mps2; %#ok<NASGU>
yawMeas = heading_rad(meas.q_wxyz);
z = meas.position_m(3);
if isempty(ps) || ~isfield(ps,'init') || ~armed
    ps = struct('init',true,'ref_z',max(z,0),'yaw_ref',yawMeas,'hold_xy',[], ...
        'prev_throttle_mode',pilot.throttle_mode);
end
if ~strcmp(ps.prev_throttle_mode,pilot.throttle_mode)
    ps.ref_z = max(z,0); ps.prev_throttle_mode = pilot.throttle_mode;   % bumpless mode change
end
sr = shape(pilot.roll,pc); sp = shape(pilot.pitch,pc); sy = shape(pilot.yaw,pc);
% ---- throttle ----
ref = struct(); onGround = false;
if strcmp(pilot.throttle_mode,'manual')
    ref.throttle_mode = 'manual';
    ref.collective_cmd = max(0,min(1,pilot.throttle));
    ps.ref_z = max(z,0);
else
    st = shape(pilot.throttle,pc);
    ps.ref_z = ps.ref_z + st*pc.max_climb_mps*dt;
    if st ~= 0   % bound the reference lead only while the stick is moved
        ps.ref_z = max(z-0.5,min(z+0.5,ps.ref_z));
    end
    ps.ref_z = max(0,min(10,ps.ref_z));
    onGround = ps.ref_z <= pc.ground_idle_altitude_m && z <= 2*pc.ground_idle_altitude_m;
    if onGround
        ref.throttle_mode = 'manual'; ref.collective_cmd = 0;   % motors idle on the ground
    else
        ref.throttle_mode = 'altitude';
    end
end
% ---- yaw: heading reference integrates the stick, bounded lead (anti-windup) ----
if onGround, sy = 0; sr = 0; sp = 0; ps.yaw_ref = yawMeas; end   % no attitude demand while idling on the ground
ps.yaw_ref = wrap(ps.yaw_ref + sy*pc.max_yaw_rate_radps*dt);
lead = 0.6; ps.yaw_ref = yawMeas + max(-lead,min(lead,wrap(ps.yaw_ref-yawMeas)));
ref.yaw_rad = ps.yaw_ref; ref.tilt_limit_rad = pc.max_angle_rad;
% ---- horizontal ----
pos = meas.position_m(:); vel = meas.velocity_mps(:);
fwd = [cos(yawMeas); -sin(yawMeas)]; rgt = [-sin(yawMeas); -cos(yawMeas)];   % ENU, level FRD
stickActive = (sr ~= 0) || (sp ~= 0);
if strcmp(pilot.flight_mode,'angle')
    ref.horizontal_mode = 'angle';
    ref.attitude_cmd_rad = [sr*pc.max_angle_rad; -sp*pc.max_angle_rad];
    ps.hold_xy = [];
    ref.velocity_cmd_enu = [0;0];
else
    vcmd = (sp*fwd + sr*rgt)*pc.max_velocity_mps;
    if stickActive
        ps.hold_xy = []; ref.horizontal_mode = 'velocity'; ref.velocity_cmd_enu = vcmd;
    elseif isempty(ps.hold_xy) && norm(vel(1:2)) > 0.10
        ref.horizontal_mode = 'velocity'; ref.velocity_cmd_enu = [0;0];     % brake first
    else
        if isempty(ps.hold_xy), ps.hold_xy = pos(1:2); end
        ref.horizontal_mode = 'position'; ref.velocity_cmd_enu = [0;0];     % then hold
    end
    ref.attitude_cmd_rad = [0;0];
end
if isempty(ps.hold_xy), xy = pos(1:2); else, xy = ps.hold_xy; end
ref.position_m = [xy; ps.ref_z];
info = struct('shaped',[sr sp sy],'on_ground_idle',onGround,'heading_rad',yawMeas);
end

function y = shape(x,pc)
% sensitivity -> deadband -> expo -> clip (stick units, [-1,1])
x = x*pc.sensitivity; x = max(-1,min(1,x));
a = abs(x); db = pc.deadband;
a = max(0,(a-db)/(1-db));
y = sign(x)*((1-pc.expo)*a + pc.expo*a^3);
end
function a = wrap(a), a = atan2(sin(a),cos(a)); end
function psi = heading_rad(q)
qr = qmul([0;-1;0;0],q(:)/norm(q)); w=qr(1); x=qr(2); y=qr(3); z=qr(4);
psi = atan2(2*(w*z+x*y),1-2*(y*y+z*z));
end
function q = qmul(a,b)
q = [a(1)*b(1)-dot(a(2:4),b(2:4)); a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
end
