function [derivative, loads] = rigid_body_rhs(state, motor_thrust_N, cfg)
%RIGID_BODY_RHS Educational 6-DOF quadrotor rigid-body equations.
% Inertial frame: ENU. Body frame: FRD. q_wxyz is scalar-first Hamilton
% quaternion actively rotating body vectors into ENU. Body angular rates
% are [p;q;r] rad/s. Motor order: front-left, front-right, rear-right,
% rear-left; all thrust acts along body -Z.
%
% Required cfg fields: env.gravity_mps2, env.air_density_kgpm3,
% vehicle.mass_kg, vehicle.inertia_kgm2 (3x3), geometry.arm_length_m.
% Optional: geometry.motor_positions_body_m (3x4),
% geometry.rotor_spin_sign (4x1), propulsion.yaw_moment_coefficient_m (Q/T,
% units m), vehicle.linear_drag_N_per_mps (scalar or 3x1 body-axis values).
% Reaction torque convention: rotor angular
% momentum sign is rotor_spin_sign; airframe reaction yaw torque is
% -spin_sign*Q along body Z. This sign convention is explicit, not tied to
% commercial firmware motor labels. kQ=Q/T is an assumed parameter.

validate_inputs(state, motor_thrust_N, cfg);
pos = state.position_m(:);
vel = state.velocity_mps(:);
q = state.q_wxyz(:) / norm(state.q_wxyz(:));
omega = state.omega_body_radps(:);
thrust = motor_thrust_N(:);
m = cfg.vehicle.mass_kg;
I = cfg.vehicle.inertia_kgm2;

if isfield(cfg.geometry, 'motor_positions_body_m')
    r_motors = cfg.geometry.motor_positions_body_m;
else
    a = cfg.geometry.arm_length_m / sqrt(2);
    r_motors = [a, a, -a, -a; -a, a, a, -a; 0, 0, 0, 0];
end

R = quat_rotation_matrix(q);
force_thrust_body = [0; 0; -sum(thrust)];
force_thrust_enu = R * force_thrust_body;
force_gravity_enu = [0; 0; -m * cfg.env.gravity_mps2];

drag_coeff = zeros(3,1);
if isfield(cfg.vehicle, 'linear_drag_N_per_mps')
    drag_coeff = cfg.vehicle.linear_drag_N_per_mps;
    if isscalar(drag_coeff), drag_coeff = repmat(drag_coeff,3,1); else, drag_coeff = drag_coeff(:); end
end
vel_body = R' * vel;
force_drag_body = -drag_coeff .* vel_body;
force_drag_enu = R * force_drag_body;

moment_arm_body = zeros(3,1);
for k = 1:4
    moment_arm_body = moment_arm_body + cross(r_motors(:,k), [0;0;-thrust(k)]);
end
moment_reaction_body = zeros(3,1);
if isfield(cfg.geometry, 'rotor_spin_sign') && isfield(cfg, 'propulsion') && ...
        isfield(cfg.propulsion, 'yaw_moment_coefficient_m')
    spin = cfg.geometry.rotor_spin_sign(:);
    kQ = cfg.propulsion.yaw_moment_coefficient_m;
    moment_reaction_body(3) = sum(-spin .* kQ .* thrust);
end
moment_total_body = moment_arm_body + moment_reaction_body;
omega_dot = I \ (moment_total_body - cross(omega, I*omega));

% qdot = 1/2 * q (0,omega), equivalent scalar-first matrix form.
Omega = [0, -omega'; omega, -skew(omega)];
q_dot = 0.5 * Omega * q;

derivative.position_m = vel;
derivative.velocity_mps = (force_thrust_enu + force_gravity_enu + force_drag_enu) / m;
derivative.q_wxyz = q_dot;
derivative.omega_body_radps = omega_dot;
% Intentionally zero/pass-through: the integrated simulator inserts
% propulsion.motor_rpm_dot into this field after this 6-DOF RHS call.
derivative.motor_rpm = zeros(4,1);

loads.motor_positions_body_m = r_motors;
loads.motor_thrust_N = thrust;
loads.force_thrust_body_N = force_thrust_body;
loads.force_thrust_enu_N = force_thrust_enu;
loads.force_gravity_enu_N = force_gravity_enu;
loads.force_drag_body_N = force_drag_body;
loads.force_drag_enu_N = force_drag_enu;
loads.moment_arm_body_Nm = moment_arm_body;
loads.moment_reaction_body_Nm = moment_reaction_body;
loads.moment_total_body_Nm = moment_total_body;
end

function validate_inputs(s, thrust, cfg)
assert(isfield(s,'position_m') && numel(s.position_m)==3, 'state.position_m must be 3x1.');
assert(isfield(s,'velocity_mps') && numel(s.velocity_mps)==3, 'state.velocity_mps must be 3x1.');
assert(isfield(s,'q_wxyz') && numel(s.q_wxyz)==4 && norm(s.q_wxyz)>0, 'state.q_wxyz must be a nonzero 4-vector.');
assert(isfield(s,'omega_body_radps') && numel(s.omega_body_radps)==3, 'state.omega_body_radps must be 3x1.');
assert(numel(thrust)==4 && all(isfinite(thrust(:))) && all(thrust(:)>=0), 'motor thrust must be four finite nonnegative values.');
assert(cfg.vehicle.mass_kg>0 && all(size(cfg.vehicle.inertia_kgm2)==[3 3]), 'Invalid mass or inertia.');
assert(cfg.geometry.arm_length_m>0, 'Arm length must be positive.');
end

function R = quat_rotation_matrix(q)
w=q(1); x=q(2); y=q(3); z=q(4);
R = [1-2*(y*y+z*z), 2*(x*y-z*w),   2*(x*z+y*w); ...
     2*(x*y+z*w),   1-2*(x*x+z*z), 2*(y*z-x*w); ...
     2*(x*z-y*w),   2*(y*z+x*w),   1-2*(x*x+y*y)];
end
function S = skew(v)
S = [0 -v(3) v(2); v(3) 0 -v(1); -v(2) v(1) 0];
end
