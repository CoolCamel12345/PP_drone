function [sim, out] = sim_step(sim, pilot)
%SIM_STEP Advance the closed-loop simulation by one step (dt = cfg.simulation.dt_s).
% Signal flow: truth -> sensors -> [pilot mapping] -> controller_step (cascaded
% PID + mixer) -> propulsion (command->RPM lag->thrust/current) -> rigid_body_rhs
% -> explicit Euler. Used unchanged by run_demo (Scenario mode) and the app.
% pilot: struct of stick/mode fields (Pilot mode) or [] (Scenario mode).
% out: quantities for logging/telemetry, evaluated at the START of the step.
sim = ppdr.sim_events(sim);
cfg = sim.cfg; dt = sim.dt; truth = sim.state;
[meas, sim.ss] = ppdr.sensors_step(truth, sim.ss, cfg, dt);
if strcmp(sim.mode,'pilot')
    sim.armed = logical(pilot.armed);
    [sim.reference, sim.ps, pinfo] = ppdr.pilot_mapping(pilot, sim.ps, meas, cfg, dt, sim.armed);
else
    pinfo = [];
end
diag = [];
if strcmp(sim.mode,'scenario') && strcmp(sim.scenario.mode,'open_loop_motor_step')
    if sim.k*dt >= sim.scenario.command_step_time_s
        u = sim.scenario.motor_command_high(:);
    else
        u = sim.scenario.motor_command_low(:);
    end
else
    [u, sim.cs, diag] = ppdr.controller_step(sim.reference, meas, sim.cs, cfg, dt);
end
if ~sim.armed, u = zeros(4,1); end
motor = ppdr.propulsion(u, truth.motor_rpm, cfg.simulation.battery_voltage_V, cfg, dt);
[deriv, loads] = ppdr.rigid_body_rhs(truth, motor.thrust_N, cfg);
deriv.motor_rpm = motor.motor_rpm_dot;
out = struct('t',sim.k*dt,'truth',truth,'meas',meas,'u',u,'motor',motor,'diag',diag, ...
    'loads',loads,'pilot_info',pinfo,'reference',sim.reference,'armed',sim.armed);
s = truth;
s.position_m = s.position_m + deriv.position_m*dt;
s.velocity_mps = s.velocity_mps + deriv.velocity_mps*dt;
s.q_wxyz = s.q_wxyz + deriv.q_wxyz*dt; s.q_wxyz = s.q_wxyz/norm(s.q_wxyz);
s.omega_body_radps = s.omega_body_radps + deriv.omega_body_radps*dt;
s.motor_rpm = s.motor_rpm + deriv.motor_rpm*dt;
% Minimal flat ground plane (z>=0, no friction/attitude constraint/bounce). Simplification.
if s.position_m(3) < 0
    s.position_m(3) = 0;
    if s.velocity_mps(3) < 0, s.velocity_mps(3) = 0; end
end
sim.state = s;
sim.energy_J = sim.energy_J + motor.energy_increment_J;
out.energy_J = sim.energy_J;
sim.k = sim.k + 1; sim.t = sim.k*dt; sim.last = out;
end
