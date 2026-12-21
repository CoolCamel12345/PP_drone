root='/Users/warrenschindler/Documents/PP_drone/PP_drone';
cd([root '/Simulation/MATLAB']); addpath(genpath(pwd));
out='/private/tmp/claude-501/s/211838393208/scratchpad/sim/';
base = ppdr.default_config();
sets = {'v1_original','gentle','baseline_v2','aggressive'};
cfgs = cell(1,4);
c = base; c.controller.rate_roll.kp=0.0015; c.controller.rate_roll.ki=0.0005; c.controller.rate_roll.kd=2e-5;
c.controller.rate_pitch=c.controller.rate_roll; c.controller.rate_yaw.kp=0.001; c.controller.rate_yaw.ki=0.0002; cfgs{1}=c;
cfgs{2}=setgains(base,0.0028,0.0009,3.5e-5,4,0.5,1.0,0.03,0.015,1.5);
cfgs{3}=base;
cfgs{4}=setgains(base,0.008,0.0026,1.0e-4,8,2.0,2.0,0.06,0.03,3.0);
for i=1:4
  cfg=cfgs{i}; cfg.simulation.duration_s=20;
  rc=run_demo(cfg,false,ppdr.default_scenario('combined_step'));
  rr=run_demo(cfg,false,ppdr.default_scenario('roll_disturbance'));
  writematrix([rc.time_s rc.position_m rad2deg(rc.euler_rad)],[out 'gs_comb_' sets{i} '.csv']);
  writematrix([rr.time_s rad2deg(rr.euler_rad)],[out 'gs_roll_' sets{i} '.csv']);
end
function c = setgains(c,kpr,kir,kdr,ka,kpp,kdp,kyp,kyi,kya)
c.controller.rate_roll.kp=kpr; c.controller.rate_roll.ki=kir; c.controller.rate_roll.kd=kdr;
c.controller.rate_pitch=c.controller.rate_roll; c.controller.attitude_roll.kp=ka; c.controller.attitude_pitch=c.controller.attitude_roll;
c.controller.position_kp=[kpp;kpp]; c.controller.position_kd=[kdp;kdp];
c.controller.rate_yaw.kp=kyp; c.controller.rate_yaw.ki=kyi; c.controller.attitude_yaw.kp=kya;
end
