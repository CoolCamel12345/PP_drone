root='/Users/warrenschindler/Documents/PP_drone/PP_drone';
cd([root '/Simulation/MATLAB']); addpath(genpath(pwd));
out='/private/tmp/claude-501/s/211838393208/scratchpad/sim/';
s=load([root '/reports/scenarios/scenario_results.mat']);
nm={'hover','roll_disturbance','pitch_disturbance','yaw_command','altitude_disturbance','combined_step'};
for i=1:numel(nm)
  r=s.S.(nm{i}); T=[r.time_s r.position_m r.velocity_mps rad2deg(r.euler_rad) rad2deg(r.attitude_ref_rad) r.omega_body_radps r.u_motor r.motor_rpm r.motor_thrust_N r.battery_current_A r.total_thrust_N r.reference_position_m rad2deg(r.reference_yaw_rad)];
  writematrix(T,[out 'run_' nm{i} '.csv']);
end
% open loop
o=analyze_open_loop_plant([],false);
writematrix(o.A,[out 'A_open.csv']); writematrix(o.B,[out 'B_open.csv']); writematrix(o.x0,[out 'x0_open.csv']); writematrix(o.u0,[out 'u0_open.csv']);
p=eig(o.A); writematrix([real(p) imag(p)],[out 'poles_open.csv']);
disp(o.ctrb_rank)
% closed loop
cfg=ppdr.default_config();
L=analyze_linear_model(cfg,false);
writematrix(L.Ad,[out 'Ad_closed.csv']);
% blocks via modal transform + sparsity
Ad=L.Ad; n=27; dt=cfg.simulation.dt_s;
bins=blocks_of(Ad);
lab={'1','2','3','4'};
rows=[];
for b=1:max(bins)
  idx=find(bins==b); sb=blockpoles(Ad,idx,dt);
  zeta=-real(sb)./abs(sb);
  fprintf('BLOCK %d states %s n=%d maxRe=%.4f\n',b,mat2str(idx'),numel(idx),max(real(sb)));
  for j=1:numel(sb), rows=[rows; b real(sb(j)) imag(sb(j)) zeta(j)]; end
end
writematrix(rows,[out 'closed_poles_blocks.csv']);
writematrix([real(L.poles_s) imag(L.poles_s)],[out 'closed_poles_all.csv']);
for b=1:max(bins)
  idx=find(bins==b);
  f=@(mult) blockmax(cfg,mult,idx,b);
  mm=[1 1.5 2 3 4 6 8 12 16 24]; found=NaN; lo=1; hi=1;
  for k=2:numel(mm), if f(mm(k))>=0, lo=mm(k-1); hi=mm(k); found=1; break; end, end
  if isnan(found), fprintf('MARGIN block %d stable to x24 tau\n',b); continue; end
  for it=1:30, mid=(lo+hi)/2; if f(mid)>=0, hi=mid; else lo=mid; end, end
  fprintf('MARGIN block %d tau crit mult %.3f (%.1f ms)\n',b,hi,hi*40);
end
function bins=blocks_of(Ad)
 n=27; M=[1,1,1,-1;1,-1,1,1;1,-1,-1,-1;1,1,-1,1]; T=eye(n); T(13:16,13:16)=M;
 At=T\Ad*T; D=At-eye(n); Z=abs(D)>1e-6; G=graph(Z|Z'); bins=conncomp(G);
end
function sb=blockpoles(Ad,idx,dt)
 n=27; M=[1,1,1,-1;1,-1,1,1;1,-1,-1,-1;1,1,-1,1]; T=eye(n); T(13:16,13:16)=M;
 At=T\Ad*T; sb=log(eig(At(idx,idx)))/dt; [~,k]=sort(real(sb),'descend'); sb=sb(k);
end
function v=blockmax(cfg,mult,idx,b)
 c=cfg; c.motor_dynamics.tau_s=cfg.motor_dynamics.tau_s*mult;
 L=analyze_linear_model(c,false); bins=blocks_of(L.Ad); v=max(real(blockpoles(L.Ad,find(bins==b),cfg.simulation.dt_s)));
end
