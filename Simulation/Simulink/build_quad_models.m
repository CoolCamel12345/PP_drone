function build_quad_models()
%BUILD_QUAD_MODELS Create the System Composer architecture + Simulink behaviours.
%   Run from any folder. Generates, next to this file:
%     QuadRollArchitecture.slx   System Composer architecture (6 components)
%     RefGenerator_beh.slx ... RollDynamics_beh.slx   Simulink behaviour per component
%   Parameters come from the base workspace (see load_quad_workspace.m).
%   Simulation only; plant values are placeholders (params_quad.m).

here = fileparts(mfilename('fullpath'));
oldDir = cd(here); cleanup = onCleanup(@() cd(oldDir));
mdl = 'QuadRollArchitecture';
if bdIsLoaded(mdl), close_system(mdl,0); end
beh = {'RefGenerator','AngleController','RateController','MotorActuator','RollDynamics','Sensors'};
for k=1:numel(beh)
    if bdIsLoaded([beh{k} '_beh']), close_system([beh{k} '_beh'],0); end
end
warning('off','MATLAB:DELETE:FileNotFound');
delete([mdl '.slx']); for k=1:numel(beh), delete([beh{k} '_beh.slx']); end
if exist('QuadProfile.xml','file'), delete('QuadProfile.xml'); end

%% Profile: stereotype that records the role of each element in the loop
prof = systemcomposer.createProfile('QuadProfile');
st = addStereotype(prof,'LoopElement','AppliesTo','Component');
addProperty(st,'Role','Type','string');
addProperty(st,'KeyParameters','Type','string');
addProperty(st,'Status','Type','string');
save(prof,here);

%% Architecture
m = systemcomposer.createModel(mdl);
applyProfile(m,'QuadProfile');
arch = m.Architecture;
names = {'RefGenerator','AngleController','RateController','MotorActuator','RollDynamics','Sensors'};
cmp = struct();
for k=1:numel(names), cmp.(names{k}) = addComponent(arch,names{k}); end

port = @(c,n,d) addPort(c.Architecture,n,d);
port(cmp.RefGenerator,   'phi_ref','out');
port(cmp.AngleController,'phi_ref','in');  port(cmp.AngleController,'phi_meas','in');
port(cmp.AngleController,'p_ref','out');
port(cmp.RateController, 'p_ref','in');    port(cmp.RateController,'p_meas','in');
port(cmp.RateController, 'u_effort','out');
port(cmp.MotorActuator,  'u_effort','in'); port(cmp.MotorActuator,'F_effort','out');
port(cmp.RollDynamics,   'F_effort','in'); port(cmp.RollDynamics,'phi','out'); port(cmp.RollDynamics,'p','out');
port(cmp.Sensors,        'phi','in');      port(cmp.Sensors,'p','in');
port(cmp.Sensors,        'phi_meas','out');port(cmp.Sensors,'p_meas','out');

gp = @(c,n) getPort(cmp.(c),n);
connect(gp('RefGenerator','phi_ref'),   gp('AngleController','phi_ref'));
connect(gp('AngleController','p_ref'),  gp('RateController','p_ref'));
connect(gp('RateController','u_effort'),gp('MotorActuator','u_effort'));
connect(gp('MotorActuator','F_effort'), gp('RollDynamics','F_effort'));
connect(gp('RollDynamics','phi'),       gp('Sensors','phi'));
connect(gp('RollDynamics','p'),         gp('Sensors','p'));
connect(gp('Sensors','phi_meas'),       gp('AngleController','phi_meas'));
connect(gp('Sensors','p_meas'),         gp('RateController','p_meas'));

% Top-level ports for logging (true state phi, command, effort)
aPhi = addPort(arch,'phi_true','out');  aRef = addPort(arch,'phi_ref_log','out');
aU   = addPort(arch,'u_effort_log','out');
connect(gp('RollDynamics','phi'), aPhi);
connect(gp('RefGenerator','phi_ref'), aRef);
connect(gp('RateController','u_effort'), aU);

% Roles / parameters recorded on the architecture (visible in Property Inspector)
role = {'Reference','Outer loop: attitude P','Inner loop: rate PI + limit','Actuator','Plant','Sensor'};
keyp = {'step size, time [rad, s]','K_angle [1/s]','Kp_rate, Ki_rate, u_max', ...
        'tau_motor [s]','K_alpha [rad/s^2 per unit], Jxx','tau_gyro, tau_angle [s]'};
stat = {'user-set','tuned on placeholder plant','tuned on placeholder plant', ...
        'PLACEHOLDER','PLACEHOLDER / REF-DATA','PLACEHOLDER'};
for k=1:numel(names)
    applyStereotype(cmp.(names{k}),'QuadProfile.LoopElement');
    setProperty(cmp.(names{k}),'QuadProfile.LoopElement.Role',role{k});
    setProperty(cmp.(names{k}),'QuadProfile.LoopElement.KeyParameters',keyp{k});
    setProperty(cmp.(names{k}),'QuadProfile.LoopElement.Status',stat{k});
end

%% Simulink behaviour per component
for k=1:numel(names)
    createSimulinkBehavior(cmp.(names{k}),[names{k} '_beh']);
end
fill_RefGenerator;   fill_AngleController; fill_RateController;
fill_MotorActuator;  fill_RollDynamics;    fill_Sensors;

set_param(mdl,'StopTime','4','SolverType','Variable-step','Solver','ode45','MaxStep','0.002', ...
    'SaveOutput','on','OutputSaveName','yout','SaveFormat','Dataset');
% arrangeSystem failed silently (all components stacked); place explicitly in signal-flow order.
order = {'RefGenerator','AngleController','RateController','MotorActuator','RollDynamics','Sensors'};
for i_ = 1:numel(order)
    c_ = arch.getComponent(order{i_}); w_ = 140; h_ = 100;
    if i_ <= 5, x_ = 60 + (i_-1)*(w_+80); y_ = 120; else, x_ = 60 + 3*(w_+80); y_ = 320; end
    set_param(c_.SimulinkHandle,'Position',[x_ y_ x_+w_ y_+h_]);
end   %#ok<*NOCOMMA>
save(m);
fprintf('Built %s with %d components.\n',mdl,numel(names));

%% ---- behaviour fillers (nested so they share `names`) ----
    function fill_RefGenerator
        b='RefGenerator_beh'; load_system(b); clear_ports(b);
        add_block('simulink/Sources/Step',[b '/Roll step'],'Time','step_time_s','Before','0','After','step_size_rad','Position',[60 60 110 90]);
        out = find_out(b,'phi_ref'); wire(b,'Roll step',out);
        save_system(b);
    end
    function fill_AngleController
        b='AngleController_beh'; load_system(b); clear_ports(b);
        add_block('simulink/Math Operations/Sum',[b '/Angle error'],'Inputs','+-','Position',[140 60 160 90]);
        add_block('simulink/Math Operations/Gain',[b '/K_angle'],'Gain','K_angle','Position',[200 60 260 90]);
        wire(b,find_in(b,'phi_ref'),'Angle error',1); wire(b,find_in(b,'phi_meas'),'Angle error',2);
        wire(b,'Angle error','K_angle'); wire(b,'K_angle',find_out(b,'p_ref'));
        save_system(b);
    end
    function fill_RateController
        b='RateController_beh'; load_system(b); clear_ports(b);
        add_block('simulink/Math Operations/Sum',[b '/Rate error'],'Inputs','+-','Position',[140 60 160 90]);
        add_block('simulink/Continuous/PID Controller',[b '/Rate PI'],'Controller','PI', ...
            'P','Kp_rate','I','Ki_rate','Position',[210 55 270 95]);
        add_block('simulink/Discontinuities/Saturation',[b '/Effort limit'],'UpperLimit','u_effort_max', ...
            'LowerLimit','-u_effort_max','Position',[320 60 360 90]);
        wire(b,find_in(b,'p_ref'),'Rate error',1); wire(b,find_in(b,'p_meas'),'Rate error',2);
        wire(b,'Rate error','Rate PI'); wire(b,'Rate PI','Effort limit');
        wire(b,'Effort limit',find_out(b,'u_effort'));
        save_system(b);
    end
    function fill_MotorActuator
        b='MotorActuator_beh'; load_system(b); clear_ports(b);
        add_block('simulink/Continuous/Transfer Fcn',[b '/Motor+prop lag'],'Numerator','[1]', ...
            'Denominator','[tau_motor_s 1]','Position',[160 55 260 95]);
        wire(b,find_in(b,'u_effort'),'Motor+prop lag'); wire(b,'Motor+prop lag',find_out(b,'F_effort'));
        save_system(b);
    end
    function fill_RollDynamics
        b='RollDynamics_beh'; load_system(b); clear_ports(b);
        add_block('simulink/Continuous/State-Space',[b '/Roll rigid body'],'A','[0 1;0 0]', ...
            'B','[0;K_alpha_radps2_per_u]','C','eye(2)','D','[0;0]','Position',[170 50 290 100]);
        add_block('simulink/Signal Routing/Demux',[b '/Split phi,p'],'Outputs','2','Position',[330 55 335 95]);
        wire(b,find_in(b,'F_effort'),'Roll rigid body'); wire(b,'Roll rigid body','Split phi,p');
        wire(b,'Split phi,p',find_out(b,'phi'),1,1); wire(b,'Split phi,p',find_out(b,'p'),1,2);
        save_system(b);
    end
    function fill_Sensors
        b='Sensors_beh'; load_system(b); clear_ports(b);
        add_block('simulink/Continuous/Transfer Fcn',[b '/Angle estimate lag'],'Denominator','[tau_angle_s 1]','Position',[160 40 260 70]);
        add_block('simulink/Continuous/Transfer Fcn',[b '/Gyro lag'],'Denominator','[tau_gyro_s 1]','Position',[160 120 260 150]);
        wire(b,find_in(b,'phi'),'Angle estimate lag'); wire(b,'Angle estimate lag',find_out(b,'phi_meas'));
        wire(b,find_in(b,'p'),'Gyro lag');             wire(b,'Gyro lag',find_out(b,'p_meas'));
        save_system(b);
    end
end

%% ---------- helpers ----------
function clear_ports(~), end   % ports are kept; only blocks we add are wired

function blk = find_in(b,name)
blk = find_port(b,name,'Inport');
end
function blk = find_out(b,name)
blk = find_port(b,name,'Outport');
end
function blk = find_port(b,name,type)
list = find_system(b,'SearchDepth',1,'BlockType',type);
for i=1:numel(list)
    pn = '';
    try, pn = get_param(list{i},'PortName'); catch, end
    if strcmp(pn,name) || endsWith(list{i},name), blk = list{i}(numel(b)+2:end); return; end
end
error('Port %s not found in %s (have: %s)',name,b,strjoin(list,', '));
end
function wire(b,src,dst,dp,sp)
if nargin<4, dp=1; end
if nargin<5, sp=1; end
add_line(b,sprintf('%s/%d',src,sp),sprintf('%s/%d',dst,dp),'autorouting','smart');
end
