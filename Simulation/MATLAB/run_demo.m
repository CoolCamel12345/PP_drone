function results = run_demo(cfg, showFigures, scenario)
%RUN_DEMO Run preliminary educational closed-loop quad simulation.
% Simulation only; empirical propulsion reference is not proposed 3S hardware.
if nargin < 1 || isempty(cfg), cfg = ppdr.default_config(); end
if nargin < 2, showFigures = true; end
if nargin < 3 || isempty(scenario), scenario=ppdr.default_scenario('hover'); end
% Scenario mode. The loop body lives in ppdr.sim_step, shared with Pilot mode
% (interactive app); this function only schedules the scenario and logs results.
sim = ppdr.sim_init(cfg, scenario, 'scenario');
dt = sim.dt;
N = round(cfg.simulation.duration_s/dt) + 1;
t = (0:N-1)' .* dt;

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
    sim = ppdr.sim_events(sim);
    state = sim.state; reference = sim.reference;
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

    [sim,out]=ppdr.sim_step(sim,[]);
    if ~isempty(out.diag)
        results.attitude_ref_rad(k,:)=out.diag.attitude_ref_rad';
        results.rate_ref_radps(k,:)=out.diag.rate_ref_radps';
    end
    results.u_motor(k,:)=out.u';
    results.motor_thrust_N(k,:)=out.motor.thrust_N';
    results.motor_current_A(k,:)=out.motor.current_A';
    results.battery_current_A(k)=out.motor.total_current_A;
    results.total_thrust_N(k)=out.motor.total_thrust_N;
    results.energy_J(k+1)=out.energy_J;
end
reference = sim.reference;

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
