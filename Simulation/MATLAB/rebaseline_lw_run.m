function T = rebaseline_lw_run()
%REBASELINE_LW_RUN Re-run scenarios on the LW re-baselined configs; writes ONLY to data/rebaseline_2026-12-21/.
here = fileparts(mfilename('fullpath')); addpath(genpath(here));
outDir = fullfile(fileparts(fileparts(here)),'data','rebaseline_2026-12-21'); if ~exist(outDir,'dir'), mkdir(outDir); end
masses = {'A_optimistic_25pct_infill_BOMhw6g','B_nominal_40pct_infill_BOMhw8g','C_100pct_infill_BOMhw8g','E_100pct_infill_steelCADhw_pessimistic'};
props = {'Pa_VsqD4_11p1V','Plow_10p5V_KVeff2250','Pnom_11p1V_KVeff2490','Phigh_12p6V_KVeff2640'};
gains = {'v2','scaled'};
rows = evalcase(ppdr.default_config(),'OLD_baseline_350g','1606_4S_table','v2');
for im=1:numel(masses), for ip=1:numel(props), for ig=1:numel(gains)
    cfg = ppdr.config_lw_rebaseline(masses{im},props{ip},gains{ig});
    rows = [rows; evalcase(cfg,masses{im},props{ip},gains{ig})]; %#ok<AGROW>
end, end, end
T = cell2table(rows,'VariableNames',{'mass_scenario','prop_case','gains','mass_g','Ixx_kgm2','arm_m','tw_max','hover_cmd','hover_thrust_per_motor_gf','hover_I_A','lin_stable','lin_max_re_s', ...
    'hover_alt_err_m','roll_peak_deg','roll_settle2deg_s','roll_final_deg','pitch_peak_deg','pitch_settle2deg_s','alt_dip_m','alt_recovered_m','combined_pos_err_m','combined_max_tilt_deg','sat_frac_combined','ran_ok'});
writetable(T,fullfile(outDir,'rebaseline_results.csv'));
end
function r = evalcase(cfg,mname,pname,gname)
nan_ = NaN; m = cfg.vehicle.mass_kg; W = m*cfg.env.gravity_mps2;
tw = 4*max(cfg.propulsion.thrust_N)/W; hc = cfg.controller.hover_command;
r = {mname,pname,gname,m*1000,cfg.vehicle.inertia_kgm2(1,1),cfg.geometry.arm_length_m,tw,hc,W/4/9.80665*1000,nan_,false,nan_, nan_,nan_,nan_,nan_,nan_,nan_,nan_,nan_,nan_,nan_,nan_,false};
if isnan(hc), return; end
try
    L = analyze_linear_model(cfg,false); r{11}=L.stable; r{12}=L.max_real_s;
catch ME
    fprintf('lin fail %s\n',ME.message);
end
try
    c = cfg; c.simulation.duration_s=30; h = run_demo(c,false,ppdr.default_scenario('hover')); t=h.time_s; tail=t>=t(end)-5;
    r{10}=mean(h.battery_current_A(tail)); r{13}=abs(mean(h.position_m(tail,3))-1);
    c = cfg; c.simulation.duration_s=10;
    for nm = {'roll_disturbance','pitch_disturbance'}
        sc = ppdr.default_scenario(nm{1}); d = run_demo(c,false,sc); t=d.time_s; eul=rad2deg(d.euler_rad);
        ax = 1+strcmp(nm{1},'pitch_disturbance'); kd=t>=sc.disturbance_time_s;
        pk = max(abs(eul(kd,ax))); out = abs(eul(:,ax))>2 & kd; lastout = find(out,1,'last');
        if isempty(lastout), ts=0; elseif lastout==numel(t), ts=Inf; else, ts=t(lastout)-sc.disturbance_time_s; end
        if ax==1, r{14}=pk; r{15}=ts; r{16}=abs(eul(end,1)); else, r{17}=pk; r{18}=ts; end
    end
    sc = ppdr.default_scenario('altitude_disturbance'); d = run_demo(c,false,sc); t=d.time_s;
    r{19}=1-min(d.position_m(t>=2,3)); r{20}=abs(mean(d.position_m(t>=t(end)-2,3))-1);
    sc = ppdr.default_scenario('combined_step'); d = run_demo(c,false,sc); t=d.time_s; tail=t>=t(end)-2;
    r{21}=norm(mean(d.position_m(tail,:),1)-[0.25 0.25 1.2]); r{22}=max(max(abs(rad2deg(d.euler_rad(:,1:2)))));
    r{23}=mean(any(d.u_motor(1:end-1,:)>=0.999 | d.u_motor(1:end-1,:)<=1e-3,2)); r{24}=true;
catch ME
    fprintf('run fail %s %s %s: %s\n',mname,pname,gname,ME.message);
end
fprintf('%-40s %-22s %-6s m=%6.1f TW=%5.2f hc=%.3f stable=%d reS=%+.3f roll_pk=%.2f ts=%.2f\n',mname,pname,gname,m*1000,tw,hc,r{11},r{12},r{14},r{15});
end
