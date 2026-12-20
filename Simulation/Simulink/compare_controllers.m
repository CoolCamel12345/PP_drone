function R = compare_controllers(saveOut)
%COMPARE_CONTROLLERS Step response / tracking error / control effort for three
%   controller settings, simulated in the System Composer architecture
%   (QuadRollArchitecture) and cross-checked against the linear model.
%   Simulation only; plant values are placeholders (params_quad.m).
if nargin<1, saveOut=true; end
here = fileparts(mfilename('fullpath')); addpath(here);
outDir = fullfile(fileparts(fileparts(here)),'reports'); if ~exist(outDir,'dir'), mkdir(outDir); end
mdl = 'QuadRollArchitecture';
if ~exist([mdl '.slx'],'file'), build_quad_models(); end
load_system(mdl);
names = {'gentle','baseline','aggressive'}; col = lines(3);
step_deg = 10;
f = figure('Color','w','Name','Roll controller comparison','Position',[100 100 900 800]);
tl = tiledlayout(f,3,1,'TileSpacing','compact');
ax1=nexttile(tl); hold on; grid on; ylabel('Roll angle (deg)'); title('Step response (10 deg command, simulation only, placeholder plant)');
ax2=nexttile(tl); hold on; grid on; ylabel('Tracking error (deg)');
ax3=nexttile(tl); hold on; grid on; ylabel('Roll effort (unit throttle diff.)'); xlabel('Time (s)');
rows = cell(0,8);
for k=1:3
    P = load_quad_workspace(names{k}); c = P.ctrl.(names{k});
    out = sim(mdl,'StopTime','4');
    y = out.yout;
    phi = y.get('phi_true').Values; ref = y.get('phi_ref_log').Values; u = y.get('u_effort_log').Values;
    % Resample onto a uniform grid (lsim requires evenly spaced samples).
    t = (0:0.002:4)'; ph = rad2deg(interp1(phi.Time,phi.Data,t,'linear','extrap'));
    rf = rad2deg(interp1(ref.Time,ref.Data,t,'previous','extrap'));
    uu = interp1(u.Time,u.Data,t,'linear','extrap');
    plot(ax1,t,ph,'Color',col(k,:),'LineWidth',1.6,'DisplayName',c.name);
    plot(ax2,t,rf-ph,'Color',col(k,:),'LineWidth',1.4);
    plot(ax3,t,uu,'Color',col(k,:),'LineWidth',1.4);
    % Linear-model cross-check
    M = roll_loop_models(P,c);
    yl = lsim(M.closed_loop(1,1),deg2rad(step_deg)*(t>=0.5),t);
    err_lin = max(abs(rad2deg(yl)-ph));
    si = stepinfo(ph(t>=0.5)',t(t>=0.5)'-0.5,step_deg,0,'SettlingTimeThreshold',0.02);
    sat = mean(abs(uu)>=P.u_effort_max-1e-9);
    iae = trapz(t,abs(rf-ph));
    p = M.poles_closed;
    rows(end+1,:) = {c.name, si.Overshoot, si.SettlingTime, iae, max(abs(uu)), rms(uu), min(-real(p)./abs(p)), err_lin}; %#ok<AGROW>
end
plot(ax1,ax1.Children(1).XData, deg2rad(0)*0+step_deg*(ax1.Children(1).XData>=0.5),'k--','DisplayName','Command');
legend(ax1,'Location','southeast');
R = cell2table(rows,'VariableNames',{'Controller','Overshoot_pct','Settle2pct_s','IAE_degs', ...
    'PeakEffort','RMSEffort','LeastDampedZeta','MaxDiff_vs_linear_deg'});
disp(R)
if saveOut
    exportgraphics(f,fullfile(outDir,'roll_controller_comparison.png'),'Resolution',150);
    writetable(R,fullfile(outDir,'roll_controller_comparison.csv'));
end
end
