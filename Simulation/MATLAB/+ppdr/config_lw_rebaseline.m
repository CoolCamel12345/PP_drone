function cfg = config_lw_rebaseline(massScenario, propCase, gainMode)
%CONFIG_LW_REBASELINE New configuration (2026-12-21) for Concept_B_CAD_LW. Does NOT alter default_config.
% massScenario: name in data/rebaseline_2026-12-21/mass_inertia_scenarios.json
% propCase    : 'Pa_VsqD4_11p1V' | 'Plow_10p5V_KVeff2250' | 'Pnom_11p1V_KVeff2490' | 'Phigh_12p6V_KVeff2640'
%               (ESTIMATES scaled from the 1606/4S table, NOT measured data for XING2 1404 + 3016 on 3S)
% gainMode    : 'v2' (gains unchanged) | 'scaled' (rate/altitude gains rescaled to old loop gain)
% Simulation-only.
if nargin<3, gainMode='v2'; end
cfg = ppdr.default_config(); old = cfg;
root = fileparts(fileparts(fileparts(fileparts(mfilename('fullpath')))));
J = jsondecode(fileread(fullfile(root,'data','rebaseline_2026-12-21','mass_inertia_scenarios.json')));
names = arrayfun(@(s) string(s.name), J.scenarios);
s = J.scenarios(find(names==string(massScenario),1));
cfg.vehicle.mass_kg = s.mass_g/1000;
cfg.vehicle.inertia_kgm2 = diag(s.I_kgm2_diag(:));
cfg.geometry.arm_length_m = 0.06604;   % CAD motor centres (+/-46.7 mm) -> 66.04 mm
a = cfg.geometry.arm_length_m/sqrt(2);
cfg.geometry.motor_positions_body_m = [a,a,-a,-a; -a,a,a,-a; 0,0,0,0];
f = fullfile(fileparts(fileparts(mfilename('fullpath'))),'data',['propulsion_estimate_' propCase '_ESTIMATE_NOT_DATA.csv']);
data = readmatrix(f);
cfg.propulsion.throttle_percent = data(:,1); cfg.propulsion.rpm = data(:,2);
cfg.propulsion.thrust_N = data(:,3)*9.80665/1000; cfg.propulsion.current_A = data(:,4);
cfg.propulsion.reference_voltage_V = 11.1;
cfg.propulsion.dataset_status = ['ESTIMATE (not data): ' propCase];
cfg.simulation.battery_voltage_V = 11.1;
cfg.controller.hover_command = recalc_hover(cfg);
cfg.lw.massScenario = massScenario; cfg.lw.propCase = propCase; cfg.lw.gainMode = gainMode;
if strcmp(gainMode,'scaled') && ~isnan(cfg.controller.hover_command)
    dnew = dTdu(cfg); dold = dTdu(old); fn = {'rate_roll','rate_pitch'};
    for ax = 1:2
        Gn = 4*(cfg.geometry.arm_length_m/sqrt(2))*dnew/cfg.vehicle.inertia_kgm2(ax,ax);
        Go = 4*(old.geometry.arm_length_m/sqrt(2))*dold/old.vehicle.inertia_kgm2(ax,ax);
        for q={'kp','ki','kd'}, cfg.controller.(fn{ax}).(q{1}) = old.controller.(fn{ax}).(q{1})*Go/Gn; end
    end
    Gn = 4*cfg.propulsion.yaw_moment_coefficient_m*dnew/cfg.vehicle.inertia_kgm2(3,3);
    Go = 4*old.propulsion.yaw_moment_coefficient_m*dold/old.vehicle.inertia_kgm2(3,3);
    for q={'kp','ki','kd'}, cfg.controller.rate_yaw.(q{1}) = old.controller.rate_yaw.(q{1})*Go/Gn; end
    Gn = 4*dnew/cfg.vehicle.mass_kg; Go = 4*dold/old.vehicle.mass_kg;
    for q={'kp','ki','kd'}, cfg.controller.altitude.(q{1}) = old.controller.altitude.(q{1})*Go/Gn; end
end
end
function hc = recalc_hover(cfg)
cg = linspace(0,max(cfg.propulsion.throttle_percent)/100,1001)';
rg = interp1([0;cfg.propulsion.throttle_percent(:)/100],[0;cfg.propulsion.rpm(:)],cg,'linear');
tg = interp1([0;cfg.propulsion.rpm(:)],[0;cfg.propulsion.thrust_N(:)],rg,'linear');
hc = interp1(tg,cg,cfg.vehicle.mass_kg*cfg.env.gravity_mps2/4,'linear');
end
function d = dTdu(cfg)
u0 = cfg.controller.hover_command; h = 0.01; tau = cfg.motor_dynamics.tau_s;
hi = min(u0+h,1);
a = ppdr.propulsion(hi*ones(4,1),zeros(4,1),11.1,cfg,100*tau);
b = ppdr.propulsion((u0-h)*ones(4,1),zeros(4,1),11.1,cfg,100*tau);
d = (a.thrust_N(1)-b.thrust_N(1))/(hi-(u0-h));
end
