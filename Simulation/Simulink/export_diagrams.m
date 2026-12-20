function export_diagrams()
%EXPORT_DIAGRAMS Save PNGs of the architecture and each Simulink behaviour model.
here = fileparts(mfilename('fullpath')); addpath(here);
outDir = fullfile(fileparts(fileparts(here)),'reports','diagrams'); if ~exist(outDir,'dir'), mkdir(outDir); end
mdls = {'QuadRollArchitecture','RefGenerator_beh','AngleController_beh','RateController_beh', ...
        'MotorActuator_beh','RollDynamics_beh','Sensors_beh'};
for k=1:numel(mdls)
    load_system(mdls{k}); open_system(mdls{k});
    print(['-s' mdls{k}],'-dpng','-r150',fullfile(outDir,[mdls{k} '.png']));
end
end
