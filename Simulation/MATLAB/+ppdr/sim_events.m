function sim = sim_events(sim)
%SIM_EVENTS Apply scenario disturbances / command steps due at the current time.
% Idempotent for a given step. No-op in Pilot mode.
if ~strcmp(sim.mode,'scenario'), return, end
sc = sim.scenario; t = sim.k*sim.dt;       % same arithmetic as run_demo's t(k)
if ~sim.disturbanceApplied && t >= sc.disturbance_time_s
    sim.state.velocity_mps = sim.state.velocity_mps + sc.disturbance_velocity_enu_mps(:);
    sim.state.omega_body_radps = sim.state.omega_body_radps + sc.disturbance_omega_body_radps(:);
    sim.disturbanceApplied = true;
end
if t >= sc.command_step_time_s
    sim.reference.position_m = sc.step_reference_position_m(:);
    sim.reference.yaw_rad = sc.step_reference_yaw_rad;
end
end
