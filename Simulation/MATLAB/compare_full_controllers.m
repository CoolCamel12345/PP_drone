function R = compare_full_controllers()
%COMPARE_FULL_CONTROLLERS Compare PID gain sets on the full 6-DOF model.
% Poles come from the numerically linearised implemented loop (analyze_linear_model);
% time responses come from run_demo scenarios. Simulation only; assumed plant.
here = fileparts(mfilename('fullpath')); addpath(genpath(here));
outDir = fullfile(fileparts(fileparts(here)),'reports','scenarios');
if ~exist(outDir,'dir'), mkdir(outDir); end
base = ppdr.default_config();
sets = {'v1_original','gentle','baseline_v2','aggressive'};
cfgs = cell(1,4);
c = base;  % v1: original gains
c.controller.rate_roll.kp=0.0015; c.controller.rate_roll.ki=0.0005; c.controller.rate_roll.kd=2e-5;
c.controller.rate_pitch=c.controller.rate_roll;
c.controller.rate_yaw.kp=0.001; c.controller.rate_yaw.ki=0.0002; cfgs{1}=c;
cfgs{2}=setgains(base,0.0028,0.0009,3.5e-5,4,0.5,1.0,0.03,0.015,1.5);
cfgs{3}=base;
cfgs{4}=setgains(base,0.008,0.0026,1.0e-4,8,2.0,2.0,0.06,0.03,3.0);
rows = {}; col = lines(4);
f1 = figure('Visible','off','Position',[100 100 1000 700],'Color','w'); hold on; grid on;
f2 = figure('Visible','off','Position',[100 100 1100 900],'Color','w'); tl=tiledlayout(f2,3,1,'TileSpacing','compact');
ax1=nexttile(tl); hold(ax1,'on'); grid(ax1,'on'); ylabel(ax1,'north [m]'); title(ax1,'combined step (0.25,0.25,1.2 m, 15 deg yaw at t=2 s): north position');
ax2=nexttile(tl); hold(ax2,'on'); grid(ax2,'on'); ylabel(ax2,'yaw [deg]');
ax3=nexttile(tl); hold(ax3,'on'); grid(ax3,'on'); ylabel(ax3,'roll [deg] (roll rate kick 0.25 rad/s at 2 s)'); xlabel(ax3,'time [s]');
for i=1:4
    cfg = cfgs{i}; cfg.simulation.duration_s = 20;
    o = analyze_linear_model(cfg,false); s = o.poles_s;
    nz = s(abs(s)>1e-3); cplx = nz(abs(imag(nz))>1e-6);
    zmin = min(-real(cplx)./abs(cplx));
    % robustness: re-linearise with perturbed assumptions
    rob = struct();
    pert = {'tau x2',@(c) setf(c,'tau',2*c.motor_dynamics.tau_s); 'tau x3',@(c) setf(c,'tau',3*c.motor_dynamics.tau_s); ...
            'inertia x0.7',@(c) setf(c,'I',0.7); 'inertia x1.3',@(c) setf(c,'I',1.3)};
    maxRe_rob = zeros(1,size(pert,1));
    for k=1:size(pert,1)
        oo = analyze_linear_model(pert{k,2}(cfg),false); maxRe_rob(k)=oo.max_real_s;
    end
    % time responses
    rc = run_demo(cfg,false,ppdr.default_scenario('combined_step'));
    rr = run_demo(cfg,false,ppdr.default_scenario('roll_disturbance'));
    e = rad2deg(rc.euler_rad); t = rc.time_s;
    sat = mean(any(rc.u_motor(1:end-1,:)>=0.999 | rc.u_motor(1:end-1,:)<=1e-3,2));
    eff = trapz(t,sum(abs(rc.u_motor-mean(rc.u_motor(1:50,:),1)),2));
    pe = vecnorm(rc.position_m(:,1:2)-[0.25 0.25],2,2); ks = find(pe>0.025 & t>2,1,'last'); if isempty(ks), ks=find(t>2,1); end
    er = rad2deg(rr.euler_rad(:,1)); tr = rr.time_s;
    ksr = find(abs(er)>0.2 & tr>2,1,'last'); if isempty(ksr), tset=0; else, tset=tr(ksr)-2; end
    rows(end+1,:) = {sets{i},o.max_real_s,zmin,maxRe_rob(1),maxRe_rob(2),maxRe_rob(3),maxRe_rob(4), ...
        max(max(abs(e(:,1:2)))),t(ks)-2,max(rc.position_m(:,3))-1.2,sat,eff,max(abs(er(tr>2))),tset}; %#ok<AGROW>
    figure(f1); plot(real(s),imag(s),'x','Color',col(i,:),'LineWidth',1.5,'DisplayName',sets{i});
    plot(ax1,t,rc.position_m(:,2),'Color',col(i,:),'DisplayName',sets{i});
    plot(ax2,t,e(:,3),'Color',col(i,:)); plot(ax3,tr,er,'Color',col(i,:));
end
figure(f1); xline(0,'k'); xlabel('Re(s) [1/s]'); ylabel('Im(s) [rad/s]'); legend('Location','best');
xlim([-6 1]); title('Closed-loop poles at hover (numerically linearised implemented loop)');
exportgraphics(f1,fullfile(outDir,'poles_gain_sets.png'),'Resolution',130);
legend(ax1,'Location','best'); exportgraphics(f2,fullfile(outDir,'step_gain_sets.png'),'Resolution',130);
R = cell2table(rows,'VariableNames',{'set','max_Re_s','min_zeta','maxRe_tau_x2','maxRe_tau_x3', ...
    'maxRe_inertia_x0p7','maxRe_inertia_x1p3','max_tilt_deg','pos_settle_2cm_s','alt_overshoot_m', ...
    'sat_fraction','control_effort','roll_kick_peak_deg','roll_kick_settle_s'});
writetable(R,fullfile(outDir,'controller_comparison_6dof.csv')); disp(R);
end
function c = setgains(c,kpr,kir,kdr,ka,kpp,kdp,kyp,kyi,kya)
c.controller.rate_roll.kp=kpr; c.controller.rate_roll.ki=kir; c.controller.rate_roll.kd=kdr;
c.controller.rate_pitch=c.controller.rate_roll; c.controller.attitude_roll.kp=ka; c.controller.attitude_pitch=c.controller.attitude_roll;
c.controller.position_kp=[kpp;kpp]; c.controller.position_kd=[kdp;kdp];
c.controller.rate_yaw.kp=kyp; c.controller.rate_yaw.ki=kyi; c.controller.attitude_yaw.kp=kya;
end
function c = setf(c,what,v)
if strcmp(what,'tau'), c.motor_dynamics.tau_s=v; else, c.vehicle.inertia_kgm2=c.vehicle.inertia_kgm2*v; end
end
