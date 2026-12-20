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
[s, pinfoPlant] = ppdr.plant_step(truth, u, cfg, dt);      % motor model + 6-DOF (single physics path)
motor = pinfoPlant.motor; loads = pinfoPlant.loads;
out = struct('t',sim.k*dt,'truth',truth,'meas',meas,'u',u,'motor',motor,'diag',diag, ...
    'loads',loads,'pilot_info',pinfo,'reference',sim.reference,'armed',sim.armed);
sim.state = s;
sim.energy_J = sim.energy_J + motor.energy_increment_J;
out.energy_J = sim.energy_J;
sim.k = sim.k + 1; sim.t = sim.k*dt; sim.last = out;
end
