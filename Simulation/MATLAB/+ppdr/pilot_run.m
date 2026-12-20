function [L, sim] = pilot_run(cfg, stickFcn, duration_s, sim)
%PILOT_RUN Headless Pilot-mode session: stickFcn(t, sim) -> pilot struct per step.
% Uses ppdr.sim_step exactly as the interactive app does. Returns telemetry
% arrays (struct of vectors/matrices, decimated by cfg-free factor 5) in L.
if nargin < 4 || isempty(sim), sim = ppdr.sim_init(cfg,[],'pilot'); end
N = round(duration_s/sim.dt); dec = 5; n = ceil(N/dec);
L = []; c = 0;
for k = 1:N
    p = stickFcn(sim.t, sim);
    [sim,out] = ppdr.sim_step(sim,p);
    if mod(k-1,dec)==0
        S = ppdr.telemetry_sample(out,sim.cfg); c = c+1;
        if isempty(L)
            f = fieldnames(S);
            for i=1:numel(f)
                if ischar(S.(f{i})), L.(f{i}) = cell(n,1); else, L.(f{i}) = nan(n,numel(S.(f{i}))); end
            end
        end
        f = fieldnames(S);
        for i=1:numel(f)
            if ischar(S.(f{i})), L.(f{i}){c} = S.(f{i}); else, L.(f{i})(c,:) = S.(f{i}); end
        end
    end
end
f = fieldnames(L); for i=1:numel(f), L.(f{i}) = L.(f{i})(1:c,:); end
end
