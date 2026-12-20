function sim = sim_init(cfg, scenario, mode)
%SIM_INIT Create the steppable simulation context shared by Scenario and Pilot mode.
% sim = ppdr.sim_init(cfg, scenario)          % Scenario mode (as run_demo)
% sim = ppdr.sim_init(cfg, [], 'pilot')       % Pilot mode (stick-commanded)
% The physics path (controller_step -> propulsion -> rigid_body_rhs -> Euler)
% is ppdr.sim_step; run_demo and the interactive app both call it.
if nargin < 3, mode = 'scenario'; end
if nargin < 2 || isempty(scenario), scenario = ppdr.default_scenario('hover'); end
sim.cfg = cfg; sim.mode = mode; sim.scenario = scenario; sim.dt = cfg.simulation.dt_s;
if strcmp(mode,'scenario') && isfield(scenario,'start_at_hover') && scenario.start_at_hover
    % Begin on the hover equilibrium at the reference altitude (not mid-climb).
    cfg.simulation.initial_position_m = scenario.reference_position_m(:);
    cfg.simulation.initial_motor_rpm = interp1([0;cfg.propulsion.throttle_percent(:)/100], ...
        [0;cfg.propulsion.rpm(:)],cfg.controller.hover_command)*ones(4,1);
    sim.cfg = cfg;
end
sim.state = struct('position_m',cfg.simulation.initial_position_m(:), ...
    'velocity_mps',cfg.simulation.initial_velocity_mps(:), ...
    'q_wxyz',cfg.simulation.initial_q_wxyz(:), ...
    'omega_body_radps',cfg.simulation.initial_omega_body_radps(:), ...
    'motor_rpm',cfg.simulation.initial_motor_rpm(:));
if strcmp(mode,'scenario')
    sim.reference = struct('position_m',scenario.reference_position_m(:),'yaw_rad',scenario.reference_yaw_rad);
else
    sim.reference = struct('position_m',sim.state.position_m,'yaw_rad',0);
end
sim.cs = struct(); sim.ss = []; sim.ps = []; sim.k = 0; sim.t = 0;
sim.disturbanceApplied = false; sim.energy_J = 0; sim.armed = ~strcmp(mode,'pilot');
sim.last = [];
end
