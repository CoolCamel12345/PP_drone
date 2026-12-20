function summary = run_pilot_validation()
%RUN_PILOT_VALIDATION Scripted-stick Pilot-mode checks (headless, no GUI).
% Drives the SAME ppdr.sim_step path as the interactive app with scripted RC
% stick profiles and verifies physically consistent responses against hand
% calculations. Outputs: reports/pilot_validation/{plot_*.png, checks.csv}.
% Internal-consistency checks only; not aircraft evidence.
here = fileparts(mfilename('fullpath')); addpath(genpath(here));
outDir = fullfile(fileparts(fileparts(here)),'reports','pilot_validation');
if ~exist(outDir,'dir'), mkdir(outDir); end
cfg0 = ppdr.default_config(); g = cfg0.env.gravity_mps2; pc = cfg0.pilot;
rows = {};
shp = @(x) local_shape(x,pc);
kv = cfg0.controller.velocity_kp(1); cdm = cfg0.vehicle.linear_drag_N_per_mps(1)/cfg0.vehicle.mass_kg;
base = struct('throttle',0,'roll',0,'pitch',0,'yaw',0,'armed',true, ...
    'flight_mode','velocity','throttle_mode','altitude');
win = @(L,a,b) L.t_s>=a & L.t_s<=b;

%% 1. Hover, neutral sticks (also repeated with the placeholder sensor-noise model on)
L = run(@(t,s) base, 12); plot_run(L,'1_hover_neutral',outDir,[]);
rows = add(rows,'1 hover','altitude drift over 12 s [m] (ideal sensors)',0,max(abs(L.pos_m(:,3)-1)),max(abs(L.pos_m(:,3)-1))<0.01);
rows = add(rows,'1 hover','horizontal drift [m]',0,max(vecnorm(L.pos_m(:,1:2),2,2)),max(vecnorm(L.pos_m(:,1:2),2,2))<0.01);
rows = add(rows,'1 hover','max |roll|,|pitch| [deg]',0,max(max(abs(L.euler_true_deg(:,1:2)))),max(max(abs(L.euler_true_deg(:,1:2))))<0.1);
rows = add(rows,'1 hover','steady thrust = m g [N]',L.weight_N(1),mean(L.total_thrust_N(win(L,6,12))),abs(mean(L.total_thrust_N(win(L,6,12)))-L.weight_N(1))/L.weight_N(1)<0.01);
cn = cfg0; cn.sensors.enabled = true;
Ln = run(@(t,s) base, 12, cn); plot_run(Ln,'1b_hover_sensor_noise',outDir,'sensor noise: PLACEHOLDER model');
dz = std(Ln.pos_m(win(Ln,3,12),3)); da = max(max(abs(Ln.euler_true_deg(win(Ln,3,12),1:2))));
rows = add(rows,'1b hover, noisy sensors','altitude std [m] (bounded, informational < 0.05)',0.05,dz,dz<0.05);
rows = add(rows,'1b hover, noisy sensors','max tilt [deg] (< 2)',2,da,da<2);
rows = add(rows,'1b hover, noisy sensors','controller sees noise: |euler_meas-euler_true| rms > 0 [deg]',1e-6,rms(Ln.euler_meas_deg(:,1)-Ln.euler_true_deg(:,1)),rms(Ln.euler_meas_deg(:,1)-Ln.euler_true_deg(:,1))>1e-6);

%% 2. Climb / descend with the throttle stick (altitude mode: stick -> climb rate)
th = @(t,s) setfield(base,'throttle',0.5*(t>=1&&t<4) - 0.5*(t>=7&&t<10)); %#ok<SFLD>
L = run(th, 14); plot_run(L,'2_climb_descend',outDir,[]);
vexp = shp(0.5)*pc.max_climb_mps;
vup = mean(L.vel_mps(win(L,2.5,4),3)); vdn = mean(L.vel_mps(win(L,8.5,10),3));
rows = add(rows,'2 climb','climb rate [m/s] = shape(0.5)*max_climb',vexp,vup,abs(vup-vexp)<0.1*vexp);
rows = add(rows,'2 descend','descent rate [m/s] = -shape(0.5)*max_climb',-vexp,vdn,abs(vdn+vexp)<0.1*vexp);
rows = add(rows,'2 release','|vz| 3 s after release [m/s]',0,abs(mean(L.vel_mps(win(L,13,14),3))),abs(mean(L.vel_mps(win(L,13,14),3)))<0.03);
rows = add(rows,'2 climb','net altitude change after +/- equal stick [m] (~0)',0,mean(L.pos_m(win(L,13,14),3))-1,abs(mean(L.pos_m(win(L,13,14),3))-1)<0.1);
rows = add(rows,'2 climb','tilt stays < 1 deg [deg]',1,max(L.tilt_deg),max(L.tilt_deg)<1);

%% 3. Forward / backward with the pitch stick (velocity mode, position hold on release)
pf = @(t,s) setfield(base,'pitch',0.5*(t>=1&&t<4) - 0.5*(t>=8&&t<11)); %#ok<SFLD>
L = run(pf, 16); plot_run(L,'3_pitch_forward_back',outDir,[]);
vexp = shp(0.5)*pc.max_velocity_mps; vx = mean(L.vel_mps(win(L,3,4),1)); vyy = max(abs(L.vel_mps(win(L,2,4),2)));
vexp = vexp*kv/(kv+cdm);   % P velocity loop droop: steady drag c*v/m needs error e = c*v/(m*kv)
rows = add(rows,'3 forward','forward speed [m/s] = shape*vmax*kv/(kv+c/m) (P-loop droop from drag)',vexp,vx,abs(vx-vexp)<0.05*vexp);
rows = add(rows,'3 forward','cross-track speed [m/s]',0,vyy,vyy<0.05);
rows = add(rows,'3 forward','nose-down pitch while moving forward (pitch < 0) [deg]',-1,min(L.euler_true_deg(:,2)),min(L.euler_true_deg(:,2))<-1);
rows = add(rows,'3 backward','backward speed [m/s], droop-corrected',-vexp,mean(L.vel_mps(win(L,9.5,11),1)),abs(mean(L.vel_mps(win(L,9.5,11),1))+vexp)<0.05*vexp);
sp_end = norm(mean(L.vel_mps(win(L,15,16),1:2),1)); dr = norm(L.pos_m(end,1:2)-L.pos_m(find(L.t_s>=15,1),1:2));
rows = add(rows,'3 release','speed 4 s after release [m/s]',0,sp_end,sp_end<0.05);
rows = add(rows,'3 release','position drift last 1 s (hold) [m]',0,dr,dr<0.02);
rows = add(rows,'3 altitude','altitude held through manoeuvre [m]',0,max(abs(L.pos_m(:,3)-1)),max(abs(L.pos_m(:,3)-1))<0.05);

%% 4. Lateral movement with the roll stick (roll right -> moves to the pilot's right)
rl = @(t,s) setfield(base,'roll',0.5*(t>=1&&t<4)); %#ok<SFLD>
L = run(rl, 10); plot_run(L,'4_roll_lateral',outDir,[]);
vexp = shp(0.5)*pc.max_velocity_mps; vyy = mean(L.vel_mps(win(L,3,4),2));
vexp = vexp*kv/(kv+cdm);
rows = add(rows,'4 roll right','right speed = -Y (nose east, right wing south) [m/s], droop-corrected',-vexp,vyy,abs(vyy+vexp)<0.05*vexp);
rows = add(rows,'4 roll right','roll angle positive (right wing down) while moving right [deg]',1,max(L.euler_true_deg(:,1)),max(L.euler_true_deg(:,1))>1);
rows = add(rows,'4 roll right','forward component [m/s]',0,max(abs(L.vel_mps(win(L,2,4),1))),max(abs(L.vel_mps(win(L,2,4),1)))<0.05);

%% 5. Yaw with the yaw stick
ya = @(t,s) setfield(base,'yaw',0.5*(t>=1&&t<3)); %#ok<SFLD>
L = run(ya, 8); plot_run(L,'5_yaw',outDir,[]);
rate_exp = shp(0.5)*rad2deg(pc.max_yaw_rate_radps); yaw_end = mean(L.euler_true_deg(win(L,7,8),3));
rows = add(rows,'5 yaw','yaw angle gained = rate*stick time [deg] (rate lag -> within 15 %)',rate_exp*2,yaw_end,abs(yaw_end-rate_exp*2)<0.15*rate_exp*2);
rows = add(rows,'5 yaw','mean yaw rate during stick [deg/s]',rate_exp,mean(L.rates_true_dps(win(L,1.6,3),3)),abs(mean(L.rates_true_dps(win(L,1.6,3),3))-rate_exp)<0.15*rate_exp);
rows = add(rows,'5 yaw','altitude held [m]',0,max(abs(L.pos_m(:,3)-1)),max(abs(L.pos_m(:,3)-1))<0.03);
rows = add(rows,'5 yaw','roll/pitch coupling [deg]',0,max(max(abs(L.euler_true_deg(:,1:2)))),max(max(abs(L.euler_true_deg(:,1:2))))<0.5);
rows = add(rows,'5 yaw','heading held after release: final |rate| [deg/s]',0,abs(mean(L.rates_true_dps(win(L,7,8),3))),abs(mean(L.rates_true_dps(win(L,7,8),3)))<0.5);

%% 6. Combined inputs, then neutral
cb = @(t,s) setfield(setfield(setfield(setfield(base,'throttle',0.3*(t>=1&&t<4)),'pitch',0.4*(t>=1&&t<4)),'roll',-0.3*(t>=1&&t<4)),'yaw',0.3*(t>=1&&t<4)); %#ok<SFLD>
L = run(cb, 14); plot_run(L,'6_combined_then_neutral',outDir,[]);
rows = add(rows,'6 combined','no motor saturation during manoeuvre (fraction of time)',0,mean(L.sat_any),mean(L.sat_any)==0);
rows = add(rows,'6 combined','max tilt [deg] below 20 deg stick limit + 2',22,max(L.tilt_deg),max(L.tilt_deg)<22);
rows = add(rows,'6 combined','climbed (vz>0 while throttle up) [m/s]',0.1,max(L.vel_mps(:,3)),max(L.vel_mps(:,3))>0.1);
rows = add(rows,'6 neutral','speed 8 s after release [m/s] (stabilised)',0,norm(mean(L.vel_mps(win(L,13,14),:),1)),norm(mean(L.vel_mps(win(L,13,14),:),1))<0.05);
rows = add(rows,'6 neutral','attitude level 8 s after release [deg]',0,max(abs(mean(L.euler_true_deg(win(L,13,14),1:2),1))),max(abs(mean(L.euler_true_deg(win(L,13,14),1:2),1)))<0.3);

%% 7. Heading-frame consistency: yaw ~90 deg, then pitch forward -> moves along the nose
hd = @(t,s) setfield(setfield(base,'yaw',1.0*(t>=0.5&&t<1.5)),'pitch',0.5*(t>=6&&t<9)); %#ok<SFLD>
L = run(hd, 12); plot_run(L,'7_heading_frame_forward',outDir,[]);
psi = deg2rad(mean(L.euler_true_deg(win(L,5.5,6),3)));
fwd = [cos(psi); -sin(psi)]; v = mean(L.vel_mps(win(L,8,9),1:2),1)'; cosang = dot(v,fwd)/norm(v);
rows = add(rows,'7 heading frame','heading before move [deg] (~90 expected from 1 s full stick)',90,rad2deg(psi),abs(rad2deg(psi)-90)<20);
rows = add(rows,'7 heading frame','cos(angle) between velocity and nose direction',1,cosang,cosang>0.98);

%% 8. Angle mode (self-level): stick -> attitude angle -> acceleration (no position hold)
am = base; am.flight_mode = 'angle';
pa = @(t,s) setfield(am,'pitch',0.5*(t>=1&&t<3)); %#ok<SFLD>
L = run(pa, 12); plot_run(L,'8_angle_mode_pitch',outDir,[]);
thexp = -shp(0.5)*rad2deg(pc.max_angle_rad);
thm = mean(L.euler_true_deg(win(L,2,3),2));
rows = add(rows,'8 angle mode','pitch angle = -shape(0.5)*max_angle [deg]',thexp,thm,abs(thm-thexp)<0.1*abs(thexp));
k1 = find(L.t_s>=2,1); k2 = find(L.t_s>=3,1); ax = (L.vel_mps(k2,1)-L.vel_mps(k1,1))/(L.t_s(k2)-L.t_s(k1));
vbar = mean(L.vel_mps(win(L,2,3),1)); aexp = g*tand(-thm) - cdm*vbar;   % thrust tilt with altitude held, minus drag
rows = add(rows,'8 angle mode','forward accel [m/s^2] = g tan(pitch) - (c/m) v, within 7 %',aexp,ax,abs(ax-aexp)<0.07*aexp);
rows = add(rows,'8 angle mode','attitude levels after release [deg]',0,abs(mean(L.euler_true_deg(win(L,10,12),2))),abs(mean(L.euler_true_deg(win(L,10,12),2)))<0.3);
rows = add(rows,'8 angle mode','vehicle keeps coasting (no position hold) - speed at 12 s [m/s] (informational, >0.1)',0.1,abs(L.vel_mps(end,1)),abs(L.vel_mps(end,1))>0.1);

%% 9. Takeoff from the ground and landing (altitude mode, ground idle)
cg = cfg0; cg.simulation.initial_position_m = [0;0;0]; cg.simulation.initial_motor_rpm = zeros(4,1);
tk = @(t,s) setfield(base,'throttle',1.0*(t>=1&&t<2.5) - 0.7*(t>=9&&t<12)); %#ok<SFLD>
L = run(tk, 18, cg, true); plot_run(L,'9_takeoff_landing',outDir,[]);
rows = add(rows,'9 takeoff','sits on ground before stick (z at 0.5 s) [m]',0,L.pos_m(find(L.t_s>=0.5,1),3),L.pos_m(find(L.t_s>=0.5,1),3)<0.01);
rows = add(rows,'9 takeoff','reaches altitude [m] (>0.8 after 2.5 s stick)',0.8,max(L.pos_m(:,3)),max(L.pos_m(:,3))>0.8);
rows = add(rows,'9 landing','back on the ground at end [m]',0,L.pos_m(end,3),L.pos_m(end,3)<0.05);
kk = find(L.pos_m(:,3)<0.1 & L.t_s>9,1); vtd = L.vel_mps(kk,3);
rows = add(rows,'9 landing','touchdown vertical speed [m/s] (informational, > -1.5)',-1.5,vtd,vtd>-1.5);

%% 10. Manual throttle (collective) mode: hover when stick ~ hover command
mm = base; mm.throttle_mode = 'manual'; hc = cfg0.controller.hover_command;
mt = @(t,s) setfield(mm,'throttle',hc + 0.05*(t>=2&&t<4)); %#ok<SFLD>
L = run(mt, 8); plot_run(L,'10_manual_throttle',outDir,[]);
rows = add(rows,'10 manual throttle','climbs when collective raised 5 points [m/s] (>0.2)',0.2,max(L.vel_mps(:,3)),max(L.vel_mps(:,3))>0.2);
rows = add(rows,'10 manual throttle','altitude loop bypassed: collective = stick (error [-])',0,abs(L.collective(find(L.t_s>=3,1))-(hc+0.05)),abs(L.collective(find(L.t_s>=3,1))-(hc+0.05))<1e-6);

summary = cell2table(rows,'VariableNames',{'test','check','expected','measured','pass'});
writetable(summary,fullfile(outDir,'checks.csv'));
fprintf('Pilot validation: %d checks, %d passed, %d FAILED\n',height(summary),sum(summary.pass),sum(~summary.pass));
bad = summary(~summary.pass,:); if ~isempty(bad), disp(bad); end

    function L = run(fcn, T, cfgx, ground)
        if nargin < 3 || isempty(cfgx), cfgx = cfg0; hov = true; else, hov = false; end
        if nargin >= 4 && ground, hov = false; end
        if hov
            cfgx.simulation.initial_position_m = [0;0;1];
            cfgx.simulation.initial_motor_rpm = interp1([0;cfgx.propulsion.throttle_percent(:)/100], ...
                [0;cfgx.propulsion.rpm(:)],cfgx.controller.hover_command)*ones(4,1);
        end
        L = ppdr.pilot_run(cfgx,fcn,T);
    end
end

function rows = add(rows,t,c,ex,got,ok)
rows(end+1,:) = {t,c,ex,got,logical(ok)};
end
function y = local_shape(x,pc)
a = max(0,(abs(x)*pc.sensitivity-pc.deadband)/(1-pc.deadband)); y = sign(x)*((1-pc.expo)*a+pc.expo*a^3);
end

function plot_run(L,name,outDir,note)
f = figure('Visible','off','Position',[100 100 1250 820],'Color','w');
tl = tiledlayout(f,3,3,'TileSpacing','compact');
ttl = strrep(name,'_',' '); if ~isempty(note), ttl = [ttl '  (' note ')']; end
title(tl,[ttl '   [simulation only; pilot mode through ppdr.sim_step]']);
t = L.t_s;
nexttile; plot(t,L.pos_m); grid on; legend('X east','Y north','Z up','Location','best'); ylabel('position [m]');
nexttile; plot(t,L.vel_mps); grid on; ylabel('velocity [m/s]'); legend('vx','vy','vz','Location','best');
nexttile; plot(t,L.euler_true_deg); hold on; plot(t,L.att_ref_deg,'--'); grid on; ylabel('attitude true (solid) / ref (dashed) [deg]'); legend('roll','pitch','yaw','Location','best');
nexttile; plot(t,L.rates_true_dps); hold on; plot(t,L.rate_ref_dps,'--'); grid on; ylabel('body rates / ref [deg/s]');
nexttile; plot(t,L.u); grid on; ylabel('motor commands [0..1]'); legend('FL','FR','RR','RL','Location','best');
nexttile; plot(t,L.rpm); grid on; ylabel('motor RPM');
nexttile; plot(t,L.att_err_deg); grid on; ylabel('attitude error [deg]');
nexttile; plot(t,L.P(:,1)); hold on; plot(t,L.I(:,1)); plot(t,L.D(:,1)); grid on; ylabel('roll-rate PID terms'); legend('P','I','D','Location','best'); xlabel('time [s]');
nexttile; plot(t,L.total_thrust_N); hold on; yline(L.weight_N(1),'k--','m g'); grid on; ylabel('total thrust [N]'); xlabel('time [s]');
exportgraphics(f,fullfile(outDir,['plot_' name '.png']),'Resolution',110); close(f);
end
