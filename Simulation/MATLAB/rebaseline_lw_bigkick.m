function T = rebaseline_lw_bigkick()
%REBASELINE_LW_BIGKICK roll-rate kicks of 0.25, 0.7, 1.0 rad/s on a few LW configs (simulation only); output to data/rebaseline_2026-12-21/.
here = fileparts(mfilename('fullpath')); addpath(genpath(here));
outDir = fullfile(fileparts(fileparts(here)),'data','rebaseline_2026-12-21');
cases = {{'B_nominal_40pct_infill_BOMhw8g','Pnom_11p1V_KVeff2490'},{'B_nominal_40pct_infill_BOMhw8g','Pa_VsqD4_11p1V'}, ...
         {'E_100pct_infill_steelCADhw_pessimistic','Pnom_11p1V_KVeff2490'},{'E_100pct_infill_steelCADhw_pessimistic','Pa_VsqD4_11p1V'}};
rows = {};
for ic=1:numel(cases), for gm={'v2','scaled'}, for w0=[0.25 0.7 1.0]
    cfg = ppdr.config_lw_rebaseline(cases{ic}{1},cases{ic}{2},gm{1}); cfg.simulation.duration_s=10;
    sc = ppdr.default_scenario('roll_disturbance'); sc.disturbance_omega_body_radps=[w0;0;0];
    d = run_demo(cfg,false,sc); t=d.time_s; e=rad2deg(d.euler_rad(:,1)); kd=t>=sc.disturbance_time_s;
    lo = find(abs(e)>2 & kd,1,'last'); if isempty(lo), ts=0; elseif lo==numel(t), ts=Inf; else, ts=t(lo)-sc.disturbance_time_s; end
    sat = mean(any(d.u_motor(kd,:)>=0.999 | d.u_motor(kd,:)<=1e-3,2));
    rows(end+1,:) = {cases{ic}{1},cases{ic}{2},gm{1},w0,max(abs(e(kd))),ts,sat}; %#ok<AGROW>
end, end, end
T = cell2table(rows,'VariableNames',{'mass','prop','gains','kick_radps','peak_roll_deg','settle_2deg_s','sat_frac_after_kick'});
writetable(T,fullfile(outDir,'rebaseline_bigkick.csv')); disp(T);
end
