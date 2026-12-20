function T = analyze_poles(saveFigs)
%ANALYZE_POLES Open/closed-loop poles of the roll loop and how gains move them.
%   Simulation only; all plant values are placeholders (see params_quad.m).
if nargin<1, saveFigs=true; end
P = params_quad();
sets = {P.ctrl.gentle, P.ctrl.baseline, P.ctrl.aggressive};
outDir = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))),'reports');
if ~exist(outDir,'dir'), mkdir(outDir); end

%% Table: closed-loop poles, stability, dominant damping
rows = cell(0,6);
for k=1:numel(sets)
    M = roll_loop_models(P,sets{k});
    p = M.poles_closed;
    zeta_all = -real(p)./abs(p); [zmin,i] = min(zeta_all);   % least-damped pole
    si = stepinfo(M.closed_loop(1,1),'SettlingTimeThreshold',0.02);
    rows(end+1,:) = {sets{k}.name, max(real(p))<0, sprintf('%.1f ',sort(real(p),'descend')), ...
        sprintf('%.1f',abs(p(i))), sprintf('%.2f',zmin), sprintf('%.2f',si.SettlingTime)}; %#ok<AGROW>
    allPoles{k} = p; %#ok<AGROW>
end
T = cell2table(rows,'VariableNames',{'Controller','Stable','RealPartsOfPoles_radps', ...
    'LeastDamped_wn_radps','LeastDamped_zeta','Step_Ts2pct_s'});
disp(T)
M0 = roll_loop_models(P,sets{2});
fprintf('Open-loop plant poles (rad/s): %s\n', mat2str(M0.poles_open.',4));

%% Figure 1: pole map for the three settings + open loop
f1=figure('Color','w','Name','Roll loop poles'); hold on; grid on;
col = lines(3);
plot(real(M0.poles_open),imag(M0.poles_open),'kx','MarkerSize',12,'LineWidth',2);
for k=1:3
    plot(real(allPoles{k}),imag(allPoles{k}),'o','Color',col(k,:),'MarkerSize',8,'LineWidth',1.5);
end
xline(0,'k:'); xlabel('Real (rad/s)  <- faster decay'); ylabel('Imag (rad/s)  <- faster oscillation');
legend(['Open-loop plant', cellfun(@(c)c.name,sets,'uni',0)],'Location','best');
title('Closed-loop poles: all must have Re<0 for stability  [placeholder plant]');

%% Figure 2: rate-loop root locus vs Kp (inner loop dominates the response)
f2=figure('Color','w','Name','Rate loop root locus');
rlocus(M0.rate_loop_L); hold on; grid on;
for k=1:3
    Kp = sets{k}.Kp_rate; r = rlocus(M0.rate_loop_L,Kp);
    plot(real(r),imag(r),'s','Color',col(k,:),'MarkerFaceColor',col(k,:));
end
title('Inner rate loop root locus vs Kp (squares = the three settings, P only)');

%% Figure 3: dominant poles vs outer angle gain with baseline rate loop
Ks = linspace(0.5,25,60); pk = nan(numel(Ks),6);
c = P.ctrl.baseline;
for j=1:numel(Ks)
    c.K_angle = Ks(j); p = roll_loop_models(P,c).poles_closed;
    pk(j,1:numel(p)) = p(:).';
end
f3=figure('Color','w','Name','Poles vs angle gain'); hold on; grid on;
for m=1:size(pk,2), scatter(real(pk(:,m)),imag(pk(:,m)),14,Ks,'filled'); end
colorbar; xline(0,'k:'); xlabel('Real (rad/s)'); ylabel('Imag (rad/s)');
title('Poles as outer angle gain K_\phi rises 0.5 -> 25 1/s (colour); baseline rate loop');

if saveFigs
    exportgraphics(f1,fullfile(outDir,'roll_poles_map.png'),'Resolution',150);
    exportgraphics(f2,fullfile(outDir,'roll_rate_rootlocus.png'),'Resolution',150);
    exportgraphics(f3,fullfile(outDir,'roll_poles_vs_angle_gain.png'),'Resolution',150);
    writetable(T,fullfile(outDir,'roll_poles_table.csv'));
end
end
