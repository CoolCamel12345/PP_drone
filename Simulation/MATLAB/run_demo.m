function results = run_demo(cfg, showFigures, scenario)
%RUN_DEMO Run preliminary educational closed-loop quad simulation.
% Simulation only; empirical propulsion reference is not proposed 3S hardware.
if nargin < 1 || isempty(cfg), cfg = ppdr.default_config(); end
if nargin < 2, showFigures = true; end
if nargin < 3 || isempty(scenario), scenario=ppdr.default_scenario('hover'); end
dt = cfg.simulation.dt_s;
N = round(cfg.simulation.duration_s/dt) + 1;
t = (0:N-1)' .* dt;
if isfield(scenario,'start_at_hover') && scenario.start_at_hover
    % Begin on the hover equilibrium at the reference altitude so disturbances
    % are applied to a settled vehicle, not mid-climb.
    u_h = cfg.controller.hover_command;
    cfg.simulation.initial_position_m = scenario.reference_position_m(:);
    cfg.simulation.initial_motor_rpm = interp1([0;cfg.propulsion.throttle_percent(:)/100], ...
        [0;cfg.propulsion.rpm(:)],u_h)*ones(4,1);
end
state = struct('position_m',cfg.simulation.initial_position_m(:), ...
    'velocity_mps',cfg.simulation.initial_velocity_mps(:), ...
    'q_wxyz',cfg.simulation.initial_q_wxyz(:), ...
    'omega_body_radps',cfg.simulation.initial_omega_body_radps(:), ...
    'motor_rpm',cfg.simulation.initial_motor_rpm(:));
reference = struct('position_m',scenario.reference_position_m(:), ...
    'yaw_rad',scenario.reference_yaw_rad);
controllerState = struct();
disturbanceApplied = false;

results.time_s=t;
results.position_m=zeros(N,3); results.velocity_mps=zeros(N,3);
results.q_wxyz=zeros(N,4); results.euler_rad=zeros(N,3);
results.attitude_ref_rad=nan(N,3); results.rate_ref_radps=nan(N,3);
results.omega_body_radps=zeros(N,3); results.motor_rpm=zeros(N,4);
results.reference_position_m=zeros(N,3); results.reference_yaw_rad=zeros(N,1);
results.u_motor=zeros(N,4); results.motor_thrust_N=zeros(N,4);
results.motor_current_A=zeros(N,4); results.battery_current_A=zeros(N,1);
results.battery_voltage_V=cfg.simulation.battery_voltage_V*ones(N,1);
results.total_thrust_N=zeros(N,1); results.energy_J=zeros(N,1);

for k=1:N
    if ~disturbanceApplied && t(k)>=scenario.disturbance_time_s
        state.velocity_mps=state.velocity_mps+scenario.disturbance_velocity_enu_mps(:);
        state.omega_body_radps=state.omega_body_radps+scenario.disturbance_omega_body_radps(:);
        disturbanceApplied=true;
    end
    if t(k)>=scenario.command_step_time_s
        reference.position_m=scenario.step_reference_position_m(:);
        reference.yaw_rad=scenario.step_reference_yaw_rad;
    end
    % Log attitude relative to the level FRD-to-ENU orientation so level reads 0 deg.
    q_rel=quat_mul([0;-1;0;0],state.q_wxyz);
    [roll,pitch,yaw]=quat_to_euler(q_rel);
    results.position_m(k,:)=state.position_m';
    results.velocity_mps(k,:)=state.velocity_mps';
    results.q_wxyz(k,:)=state.q_wxyz';
    results.euler_rad(k,:)=[roll,pitch,yaw];
    results.omega_body_radps(k,:)=state.omega_body_radps';
    results.motor_rpm(k,:)=state.motor_rpm';
    results.reference_position_m(k,:)=reference.position_m';
    results.reference_yaw_rad(k)=reference.yaw_rad;
    if k==N, break; end

    if strcmp(scenario.mode,'open_loop_motor_step')
        if t(k)>=scenario.command_step_time_s
            u=scenario.motor_command_high(:);
        else
            u=scenario.motor_command_low(:);
        end
    else
        [u,controllerState,controlDiag]=ppdr.controller_step(reference,state,controllerState,cfg,dt);
        results.attitude_ref_rad(k,:)=controlDiag.attitude_ref_rad';
        results.rate_ref_radps(k,:)=controlDiag.rate_ref_radps';
    end
    motor=ppdr.propulsion(u,state.motor_rpm,cfg.simulation.battery_voltage_V,cfg,dt);
    [derivative,~]=ppdr.rigid_body_rhs(state,motor.thrust_N,cfg);
    derivative.motor_rpm=motor.motor_rpm_dot;

    results.u_motor(k,:)=u';
    results.motor_thrust_N(k,:)=motor.thrust_N';
    results.motor_current_A(k,:)=motor.current_A';
    results.battery_current_A(k)=motor.total_current_A;
    results.total_thrust_N(k)=motor.total_thrust_N;
    results.energy_J(k+1)=results.energy_J(k)+motor.energy_increment_J;

    state.position_m=state.position_m+derivative.position_m*dt;
    state.velocity_mps=state.velocity_mps+derivative.velocity_mps*dt;
    state.q_wxyz=state.q_wxyz+derivative.q_wxyz*dt;
    state.q_wxyz=state.q_wxyz/norm(state.q_wxyz);
    state.omega_body_radps=state.omega_body_radps+derivative.omega_body_radps*dt;
    state.motor_rpm=state.motor_rpm+derivative.motor_rpm*dt;
    % Minimal flat ground plane at z=0 (no friction, no attitude constraint, no
    % bounce): the floor cannot be fallen through. Simplification, not validated.
    if state.position_m(3)<0
        state.position_m(3)=0;
        if state.velocity_mps(3)<0, state.velocity_mps(3)=0; end
    end
end

results.u_motor(N,:)=results.u_motor(max(N-1,1),:);
results.motor_thrust_N(N,:)=results.motor_thrust_N(max(N-1,1),:);
results.motor_current_A(N,:)=results.motor_current_A(max(N-1,1),:);
results.battery_current_A(N)=results.battery_current_A(max(N-1,1));
results.total_thrust_N(N)=results.total_thrust_N(max(N-1,1));
results.reference=reference;
results.scenario_name=scenario.name;
results.config_status=cfg.propulsion.dataset_status;
if showFigures
    addpath(fullfile(fileparts(mfilename('fullpath')),'visualization'));
    plot_propulsion_map(cfg);
    plot_results(results,cfg);
    animate_quad(results,cfg,1);
end
end

function [r,p,y]=quat_to_euler(q)
w=q(1); x=q(2); yy=q(3); z=q(4);
r=atan2(2*(w*x+yy*z),1-2*(x*x+yy*yy));
s=2*(w*yy-z*x); p=asin(min(max(s,-1),1));
y=atan2(2*(w*z+x*yy),1-2*(yy*yy+z*z));
end

function q=quat_mul(a,b)
q=[a(1)*b(1)-dot(a(2:4),b(2:4)); ...
    a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
end
