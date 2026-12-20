function figures = plot_results(results, cfg)
%PLOT_RESULTS Plot logged simulation state and actuator channels.
% Visualization only: this function consumes completed simulation results and
% does not calculate forces, dynamics, or controller outputs.
%
% Required fields: time_s, position_m, velocity_mps, euler_rad, motor_rpm.
% Optional fields: u_motor, motor_thrust_N, motor_current_A,
% battery_current_A, battery_voltage_V. State arrays are N-by-channel.

arguments
    results (1,1) struct
    cfg (1,1) struct %#ok<INUSD>
end
required = {'time_s','position_m','velocity_mps','euler_rad','motor_rpm'};
for k = 1:numel(required)
    assert(isfield(results, required{k}), 'PPDrone:MissingResultField', ...
        'results.%s is required.', required{k});
end
t = results.time_s(:);
assert(size(results.position_m,1)==numel(t), 'position_m row count must match time_s.');
figures = gobjects(0);

figures(end+1) = figure('Name','PP Drone — state response','Color','w');
tl = tiledlayout(figures(end),3,1,'TileSpacing','compact');
nexttile(tl); plot(t,results.position_m(:,3),'LineWidth',1.3); hold on;
if isfield(results,'reference_position_m')
    plot(t,results.reference_position_m(:,3),'--','LineWidth',1.0);
    legend('Actual','Commanded','Location','best');
end
grid on;
ylabel('Altitude z (m)'); title('Position');
nexttile(tl); plot(t,results.velocity_mps,'LineWidth',1.1); grid on;
ylabel('Velocity (m/s)'); legend('v_E','v_N','v_U','Location','best');
nexttile(tl); plot(t,rad2deg(results.euler_rad),'LineWidth',1.1); hold on;
if isfield(results,'attitude_ref_rad')
    plot(t,rad2deg(results.attitude_ref_rad),'--','LineWidth',0.9);
    legend('Roll','Pitch','Yaw','Roll cmd','Pitch cmd','Yaw cmd','Location','best');
else
    legend('Roll','Pitch','Yaw','Location','best');
end
grid on; ylabel('Attitude (deg)'); xlabel('Time (s)');

figures(end+1) = figure('Name','PP Drone — 3D trajectory','Color','w');
plot3(results.position_m(:,1),results.position_m(:,2),results.position_m(:,3),'LineWidth',1.5);
grid on; axis equal; xlabel('East (m)'); ylabel('North (m)'); zlabel('Up (m)');
title('Vehicle trajectory'); hold on; plot3(results.position_m(1,1),results.position_m(1,2),results.position_m(1,3),'go');

figures(end+1) = figure('Name','PP Drone — motor channels','Color','w');
tl = tiledlayout(figures(end),2,2,'TileSpacing','compact');
nexttile(tl); plot(t,results.motor_rpm,'LineWidth',1.0); grid on; ylabel('RPM'); xlabel('Time (s)'); title('Motor speed');
legend('M1 FL','M2 FR','M3 RR','M4 RL','Location','best');
plotOptional(tl,t,results,'u_motor','Motor command','Normalized command');
plotOptional(tl,t,results,'motor_thrust_N','Per-motor thrust','Thrust (N)');
plotOptional(tl,t,results,'motor_current_A','Per-motor current','Current (A)');

if isfield(results,'battery_current_A') || isfield(results,'battery_voltage_V')
    figures(end+1) = figure('Name','PP Drone — battery','Color','w');
    yyaxis left;
    if isfield(results,'battery_current_A'), plot(t,results.battery_current_A,'LineWidth',1.2); ylabel('Current (A)'); end
    yyaxis right;
    if isfield(results,'battery_voltage_V'), plot(t,results.battery_voltage_V,'LineWidth',1.2); ylabel('Voltage (V)'); end
    grid on; xlabel('Time (s)'); title('Battery estimate');
end
end

function plotOptional(tl,t,results,field,titleText,yLabel)
nexttile(tl);
if isfield(results,field)
    plot(t,results.(field),'LineWidth',1.0); grid on; ylabel(yLabel); xlabel('Time (s)'); title(titleText);
else
    axis off; text(0.05,0.5,['No ',field,' data in results.']);
end
end
