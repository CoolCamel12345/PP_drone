function summary = run_all_scenarios()
%RUN_ALL_SCENARIOS Run the seven ppdr scenarios, compute metrics, apply
% independent first-principles checks, and save plots + CSV to reports/scenarios.
% Simulation only: pass/fail below is internal consistency, not aircraft evidence.
here = fileparts(mfilename('fullpath')); addpath(genpath(here));
outDir = fullfile(fileparts(fileparts(here)),'reports','scenarios');
if ~exist(outDir,'dir'), mkdir(outDir); end
names = {'hover','motor_step','roll_disturbance','pitch_disturbance', ...
         'yaw_command','altitude_disturbance','combined_step'};
dur   = [30 3 10 10 10 10 10];
cfg0 = ppdr.default_config(); m = cfg0.vehicle.mass_kg; g = cfg0.env.gravity_mps2;
W = m*g;
rows = {}; S = struct();
for i = 1:numel(names)
    cfg = cfg0; cfg.simulation.duration_s = dur(i);
    sc = ppdr.default_scenario(names{i});
    r = run_demo(cfg,false,sc);
    S.(names{i}) = r;
    t = r.time_s; dt = t(2)-t(1);
    eul = rad2deg(r.euler_rad); p = r.position_m;
    chk = {};   % {description, expected, got, pass}
    % --- generic checks ---
    qn = vecnorm(r.q_wxyz,2,2);
    chk(end+1,:) = {'quaternion norm within 1e-9 of 1',1,max(abs(qn-1)),max(abs(qn-1))<1e-9};
    chk(end+1,:) = {'all outputs finite',1,double(all(isfinite([p(:);eul(:);r.motor_rpm(:)]))),all(isfinite([p(:);eul(:);r.motor_rpm(:)]))};
    satFrac = mean(any(r.u_motor(1:end-1,:)>=0.999 | r.u_motor(1:end-1,:)<=1e-3,2));
    switch names{i}
        case 'hover'
            tail = t>=t(end)-5;
            % per-motor thrust = mg/4 and total = mg at steady state
            Tsum = mean(r.total_thrust_N(tail));
            chk(end+1,:) = {'steady total thrust = m*g [N]',W,Tsum,abs(Tsum-W)/W<0.01};
            ez = abs(mean(p(tail,3))-1);
            chk(end+1,:) = {'final altitude error < 2 cm [m]',0,ez,ez<0.02};
            drift = max(vecnorm(p(:,1:2),2,2));
            chk(end+1,:) = {'horizontal drift < 5 cm (symmetric case) [m]',0,drift,drift<0.05};
            chk(end+1,:) = {'max |roll|,|pitch| < 1 deg',0,max(max(abs(eul(:,1:2)))),max(max(abs(eul(:,1:2))))<1};
            win = t>=5 & t<=35; %#ok<NASGU>
            band = max(abs(p(t>=10,3)-1));
            chk(end+1,:) = {'altitude within +/-5 cm for t>=10 s (30 s hover criterion proxy) [m]',0.05,band,band<0.05};
            % first-principles: I = integral of power ~ P*t at hover, battery current vs table
            Ihov = mean(r.battery_current_A(tail));
            Iexp = 4*interp1([0;cfg.propulsion.rpm(:)],[0;cfg.propulsion.current_A(:)], ...
                   interp1([0;cfg.propulsion.throttle_percent(:)/100],[0;cfg.propulsion.rpm(:)],cfg.controller.hover_command));
            chk(end+1,:) = {'hover battery current matches table at hover_command [A]',Iexp,Ihov,abs(Ihov-Iexp)/Iexp<0.02};
        case 'motor_step'
            % open loop 0.1 -> 0.6 at t=1 s. 63.2% rise of RPM at t=1+tau
            k0 = find(t>=1,1); rpm_lo = r.motor_rpm(k0,1);
            rpm_hi = interp1([0;cfg.propulsion.throttle_percent(:)/100],[0;cfg.propulsion.rpm(:)],0.6);
            k63 = find(r.motor_rpm(:,1) >= rpm_lo+0.632*(rpm_hi-rpm_lo),1);
            tau_meas = t(k63)-1;
            chk(end+1,:) = {'RPM 63% rise time = tau_s [s]',cfg.motor_dynamics.tau_s,tau_meas,abs(tau_meas-cfg.motor_dynamics.tau_s)<=2*dt};
            Tfin_exp = 4*interp1([0;cfg.propulsion.rpm(:)],[0;cfg.propulsion.thrust_N(:)],rpm_hi);
            chk(end+1,:) = {'final total thrust = table value at 60% [N]',Tfin_exp,r.total_thrust_N(end-1),abs(r.total_thrust_N(end-1)-Tfin_exp)/Tfin_exp<0.01};
            % Vertical acceleration just after the step settles must be (T-W)/m - drag
            kk = find(t>=2.5,1); az = (r.velocity_mps(kk+1,3)-r.velocity_mps(kk-1,3))/(2*dt);
            vz = r.velocity_mps(kk,3);
            az_exp = (r.total_thrust_N(kk)-W - cfg.vehicle.linear_drag_N_per_mps(3)*vz)/m;
            chk(end+1,:) = {'vertical accel at t=2.5 s = (T - W - c*v)/m [m/s^2]',az_exp,az,abs(az-az_exp)<0.05*abs(az_exp)+0.05};
            below = min(p(:,3));
            chk(end+1,:) = {'ground plane enforced, z>=0 (holds by construction of the clamp, not an independent result) [m]',0,below,below>=-1e-6};
            chk(end+1,:) = {'attitude stays level in symmetric open loop [deg]',0,max(max(abs(eul))),max(max(abs(eul)))<0.01};
        case {'roll_disturbance','pitch_disturbance'}
            ax = 1 + strcmp(names{i},'pitch_disturbance');
            td = sc.disturbance_time_s; kd = t>=td;
            pk = max(abs(eul(kd,ax)));
            % lower bound on peak angle: stopping from w0 at max angular accel
            w0 = 0.25; I = cfg.vehicle.inertia_kgm2(ax,ax);
            Tn = W/4; dTdu = local_dTdu(cfg);
            du = cfg.controller.rate_roll.output_limit;
            ycoef = cfg.geometry.arm_length_m/sqrt(2);
            alpha_max = 4*ycoef*dTdu*du/I;    % all four motors, +/- du differential
            phi_min = rad2deg(w0^2/(2*alpha_max));
            chk(end+1,:) = {'peak tilt >= ideal-stopping bound w0^2/(2*alpha_max) [deg]',phi_min,pk,pk>=phi_min};
            chk(end+1,:) = {'peak tilt < 15 deg tilt limit [deg]',15,pk,pk<15};
            tail = t>=t(end)-2;
            fe = max(abs(eul(tail,ax)));
            chk(end+1,:) = {'attitude recovered to < 0.2 deg in final 2 s [deg]',0,fe,fe<0.2};
            % sign: positive roll rate (right wing down) -> thrust tilts to body right = ENU south (-Y)
            if ax==1
                s = sign(sum(eul(kd,1)>0)-sum(eul(kd,1)<0)); %#ok<NASGU>
                [~,ipk] = max(abs(eul(kd,1))); idx = find(kd,1)+ipk-1;
                chk(end+1,:) = {'first excursion roll>0 (consistent with +wx)',1,sign(eul(idx,1)),eul(idx,1)>0};
            end
            drift = max(vecnorm(p(:,1:2),2,2));
            chk(end+1,:) = {'peak horizontal excursion [m] (informational, < 0.2)',0.2,drift,drift<0.2};
            fz = abs(mean(p(tail,3))-1);
            chk(end+1,:) = {'altitude recovered to < 3 cm [m]',0,fz,fz<0.03};
        case 'yaw_command'
            tail = t>=t(end)-2; yawf = mean(eul(tail,3));
            chk(end+1,:) = {'final yaw = 20 deg within 0.5 [deg]',20,yawf,abs(yawf-20)<0.5};
            % first-principles: yaw-P demand = kp*err clipped at output_limit (1.0) and max_rate 2.0
            wcmd0 = min(cfg.controller.attitude_yaw.kp*deg2rad(20),cfg.controller.max_rate_radps(3));
            kd = find(t>=2,1)+(0:100); wpk = max(abs(r.rate_ref_radps(kd,3)));
            chk(end+1,:) = {'peak yaw-rate command = min(kp*err, limits) [rad/s]',wcmd0,wpk,abs(wpk-min(wcmd0,cfg.controller.attitude_yaw.output_limit))<0.05};
            os = max(eul(:,3))-20;
            chk(end+1,:) = {'yaw overshoot < 2 deg [deg]',2,os,os<2};
            chk(end+1,:) = {'roll/pitch disturbance from yaw maneuver < 1 deg [deg]',1,max(max(abs(eul(:,1:2)))),max(max(abs(eul(:,1:2))))<1};
            fz = abs(mean(p(tail,3))-1); chk(end+1,:) = {'altitude held < 3 cm [m]',0,fz,fz<0.03};
        case 'altitude_disturbance'
            tail = t>=t(end)-2; fz = abs(mean(p(tail,3))-1);
            chk(end+1,:) = {'altitude recovered to < 3 cm [m]',0,fz,fz<0.03};
            dip = 1-min(p(t>=2,3));
            % crude bound: free-fall distance until motors respond ~ v0*tau_motor ; and v0/wn
            chk(end+1,:) = {'peak dip is positive and < 0.25 m [m]',0.25,dip,dip>0 && dip<0.25};
            chk(end+1,:) = {'attitude stays level < 1 deg [deg]',1,max(max(abs(eul(:,1:2)))),max(max(abs(eul(:,1:2))))<1};
        case 'combined_step'
            tail = t>=t(end)-2;
            e = mean(p(tail,:),1)-[0.25 0.25 1.2];
            chk(end+1,:) = {'final position error < 3 cm [m]',0,norm(e),norm(e)<0.03};
            yawf = mean(eul(tail,3)); chk(end+1,:) = {'final yaw = 15 deg within 0.5 [deg]',15,yawf,abs(yawf-15)<0.5};
            chk(end+1,:) = {'max tilt <= 15 deg limit (+0.5) [deg]',15,max(max(abs(eul(:,1:2)))),max(max(abs(eul(:,1:2))))<=15.5};
            % first-principles: accel needed for horizontal motion = g*tan(tilt)
            amax = max(vecnorm(diff(r.velocity_mps(:,1:2))./dt,2,2));
            chk(end+1,:) = {'peak horiz accel <= g*tan(15deg) + margin [m/s^2]',g*tand(15),amax,amax<=g*tand(15)*1.3};
    end
    chk(end+1,:) = {'fraction of time any motor saturated (informational)',0,satFrac,true};
    T = cell2table(chk,'VariableNames',{'check','expected','measured','pass'});
    writetable(T,fullfile(outDir,['checks_' names{i} '.csv']));
    S.checks.(names{i}) = T;
    % --- save numeric log ---
    L = table(t,p(:,1),p(:,2),p(:,3),eul(:,1),eul(:,2),eul(:,3), ...
        r.total_thrust_N,r.battery_current_A,r.motor_rpm(:,1),r.u_motor(:,1), ...
        'VariableNames',{'t_s','east_m','north_m','up_m','roll_deg','pitch_deg','yaw_deg', ...
        'total_thrust_N','battery_current_A','rpm_FL','u_FL'});
    writetable(L(1:5:end,:),fullfile(outDir,['log_' names{i} '.csv']));
    % --- plot ---
    f = figure('Visible','off','Position',[100 100 1100 800],'Color','w');
    tl = tiledlayout(f,3,2,'TileSpacing','compact');
    title(tl,sprintf('%s  (simulation only; 4S/1606 reference propulsion, assumed mass/inertia)',strrep(names{i},'_',' ')));
    nexttile; plot(t,p); grid on; legend('East','North','Up','Location','best'); ylabel('position [m]');
    nexttile; plot(t,eul); grid on; legend('roll','pitch','yaw','Location','best'); ylabel('attitude [deg]');
    nexttile; plot(t,r.motor_rpm); grid on; ylabel('motor RPM'); legend('FL','FR','RR','RL','Location','best');
    nexttile; plot(t,r.motor_thrust_N); hold on; yline(W/4,'k--','m g/4'); grid on; ylabel('thrust per motor [N]');
    nexttile; plot(t,r.battery_current_A); grid on; ylabel('battery current [A]'); xlabel('time [s]');
    nexttile; plot(t,rad2deg(r.omega_body_radps)); grid on; ylabel('body rate [deg/s]'); xlabel('time [s]'); legend('p','q','r','Location','best');
    exportgraphics(f,fullfile(outDir,['plot_' names{i} '.png']),'Resolution',130); close(f);
    rows(end+1,:) = {names{i},height(T),sum(T.pass),sum(~T.pass)}; %#ok<AGROW>
    fprintf('%-22s checks=%2d  passed=%2d  FAILED=%d\n',names{i},height(T),sum(T.pass),sum(~T.pass));
    bad = T(~T.pass,:); if ~isempty(bad), disp(bad); end
end
summary = cell2table(rows,'VariableNames',{'scenario','n_checks','n_pass','n_fail'});
writetable(summary,fullfile(outDir,'summary.csv'));
save(fullfile(outDir,'scenario_results.mat'),'S');
end

function d = local_dTdu(cfg)
% Incremental thrust per unit normalized command at hover command (per motor).
u0 = cfg.controller.hover_command; h = 0.01; tau = cfg.motor_dynamics.tau_s;
a = ppdr.propulsion((u0+h)*ones(4,1),zeros(4,1),14.8,cfg,100*tau);
b = ppdr.propulsion((u0-h)*ones(4,1),zeros(4,1),14.8,cfg,100*tau);
d = (a.thrust_N(1)-b.thrust_N(1))/(2*h);
end
