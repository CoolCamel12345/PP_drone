function fig = plot_propulsion_map(cfg)
%PLOT_PROPULSION_MAP Plot configured empirical motor/propeller map.
% Visualization only; does not interpolate or calculate propulsion outputs.
% Uses cfg.propulsion.throttle_percent, rpm, thrust_N, current_A,
% reference_voltage_V, and dataset_status as populated by default_config().
p = cfg.propulsion;
required = {'throttle_percent','rpm','thrust_N','current_A'};
for k = 1:numel(required)
    assert(isfield(p,required{k}), 'PPDrone:MissingPropulsionField', ...
        'cfg.propulsion.%s is required.', required{k});
end
assert(numel(p.throttle_percent)==numel(p.rpm), ...
    'Throttle and RPM vectors must have equal length.');
assert(numel(p.rpm)==numel(p.thrust_N) && numel(p.rpm)==numel(p.current_A), ...
    'RPM, thrust, and current vectors must have equal length.');

fig = figure('Name','PP Drone — empirical propulsion map','Color','w');
tl = tiledlayout(fig,1,3,'TileSpacing','compact','Padding','compact');
nexttile(tl);
plot(p.throttle_percent,p.rpm,'o-','LineWidth',1.2); grid on;
xlabel('Throttle command (%)'); ylabel('Mechanical RPM'); title('RPM vs throttle');
nexttile(tl);
plot(p.rpm,p.thrust_N,'o-','LineWidth',1.2); grid on;
xlabel('Mechanical RPM'); ylabel('Thrust per motor (N)'); title('Thrust vs RPM');
nexttile(tl);
plot(p.rpm,p.current_A,'o-','LineWidth',1.2); grid on;
xlabel('Mechanical RPM'); ylabel('Current per motor (A)'); title('Current vs RPM');
if isfield(p,'reference_voltage_V')
    voltageText = sprintf('Reference test voltage: %.1f V',p.reference_voltage_V);
else
    voltageText = 'Reference test voltage: unspecified';
end
if isfield(p,'dataset_status'), statusText = p.dataset_status; else, statusText = 'Dataset status unspecified'; end
sgtitle(tl,sprintf('%s | %s',statusText,voltageText),'Interpreter','none');
end
