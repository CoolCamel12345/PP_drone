function build_architecture()
%BUILD_ARCHITECTURE Phase 1: architecture skeletons (ports + wiring, no control logic).
% Creates PPDrone_FlightController_Arch.slx (8 subsystems, feedback paths) and
% PPDrone_ClosedLoop_Arch.slx (pilot->FC->motors->plant->sensors->FC). Colour:
% green = built in the inner-loop phase, orange = later stage (stub).
here = fileparts(mfilename('fullpath')); fc_define_buses();
Gr=[0.78 0.93 0.78]; Or=[1.0 0.85 0.6]; Bl=[0.75 0.86 0.97]; Gy=[0.88 0.88 0.88];
%% ---------------- flight controller ----------------
m='PPDrone_FlightController_Arch'; if bdIsLoaded(m), close_system(m,0); end
new_system(m); open_system(m);
set_param(m,'SolverType','Fixed-step','Solver','FixedStepDiscrete','FixedStep','0.002');
inb(m,'PilotCmd',[40 150 120 170],'Bus: PilotCmd'); inb(m,'SensorBus',[40 480 120 500],'Bus: SensorBus');
add_block('simulink/Signal Routing/Bus Selector',[m '/PilotSel'],'Position',[170 100 175 240], ...
  'OutputSignals','sticks,arm,kill,flight_mode,thr_mode');
add_block('simulink/Signal Routing/Bus Selector',[m '/SensorSel'],'Position',[170 440 175 580], ...
  'OutputSignals','gyro_radps,accel_mps2,baro_alt_m,pos_enu_m,vel_enu_mps,q_sim_wxyz');
% subsystems: name, position, inputs, outputs, colour, stage label
S = {
 'FlightModeManagement',[330 60 520 150],{'flight_mode',1;'thr_mode',1;'arm',1;'failsafe_active',1},{'mode_flags',3},Or,'later stage';
 'CommandProcessing',[330 190 520 330],{'sticks',4;'flight_mode',1;'thr_mode',1;'yaw_meas_rad',1},{'att_cmd_rad',3;'manual_collective',1;'climb_cmd_mps',1},Gr,'inner-loop stage';
 'StateEstimation',[330 440 520 580],{'gyro_radps',3;'accel_mps2',3;'baro_alt_m',1;'pos_enu_m',3;'vel_enu_mps',3;'q_sim_wxyz',4},{'StateEst',1},Gr,'ideal bypass first';
 'AttitudeController',[620 190 810 300],{'att_cmd_rad',3;'euler_rad',3},{'rate_ref_radps',3;'att_err_rad',3},Gr,'inner-loop stage';
 'AngularRateController',[620 330 810 450],{'rate_ref_radps',3;'omega_radps',3;'sat_flag_prev',1},{'rate_effort',3;'rate_err_radps',3},Gr,'inner-loop stage';
 'AltitudeController',[620 60 810 150],{'climb_cmd_mps',1;'alt_m',1;'vz_mps',1;'thr_mode',1},{'collective_alt',1},Or,'later stage';
 'MotorMixer',[910 250 1090 380],{'collective',1;'rate_effort',3},{'u_cmd',4;'u_raw',4;'sat_flag',1},Gr,'inner-loop stage';
 'SafetyFailsafe',[1190 250 1370 380],{'u_cmd',4;'arm',1;'kill',1;'state_valid',1},{'MotorCmd',1;'failsafe_active',1},Gr,'arm gate first'};
for i=1:size(S,1), mk(m,S{i,1},S{i,2},S{i,3},S{i,4},S{i,5},S{i,6}); end
% state-estimate fan-out
add_block('simulink/Signal Routing/Bus Selector',[m '/EstSel'],'Position',[620 480 625 640], ...
  'OutputSignals','euler_rad,omega_radps,pos_enu_m,vel_enu_mps,valid');
% altitude select + manual/auto collective switch, feedback delays
add_block('simulink/Signal Routing/Switch',[m '/CollectiveSelect'],'Position',[860 100 900 160],'Criteria','u2 ~= 0');
add_block('simulink/Discrete/Unit Delay',[m '/SatFlag_z'],'Position',[860 470 890 500],'SampleTime','0.002');
add_block('simulink/Discrete/Unit Delay',[m '/Failsafe_z'],'Position',[1190 40 1220 70],'SampleTime','0.002');
add_block('simulink/Signal Routing/Bus Creator',[m '/DiagBus'],'Position',[1450 420 1455 560],'Inputs','8');
set_param([m '/DiagBus'],'UseBusObject','on','BusObject','FCDiag');
outb(m,'MotorCmd_out',[1520 290 1600 310]); outb(m,'FCDiag_out',[1520 480 1600 500]);
% -- wiring --
L=@(a,b) add_line(m,a,b,'autorouting','smart');
L('PilotCmd/1','PilotSel/1'); L('SensorBus/1','SensorSel/1');
L('PilotSel/1','CommandProcessing/1'); L('PilotSel/4','CommandProcessing/2'); L('PilotSel/5','CommandProcessing/3');
L('PilotSel/4','FlightModeManagement/1'); L('PilotSel/5','FlightModeManagement/2'); L('PilotSel/2','FlightModeManagement/3');
for k=1:6, L(sprintf('SensorSel/%d',k),sprintf('StateEstimation/%d',k)); end
L('StateEstimation/1','EstSel/1');
L('CommandProcessing/1','AttitudeController/1'); L('EstSel/1','AttitudeController/2');
L('AttitudeController/1','AngularRateController/1'); L('EstSel/2','AngularRateController/2');
L('SatFlag_z/1','AngularRateController/3');
L('CommandProcessing/3','AltitudeController/1'); L('PilotSel/5','AltitudeController/4');
L('CommandProcessing/2','CollectiveSelect/1'); L('PilotSel/5','CollectiveSelect/2'); L('AltitudeController/1','CollectiveSelect/3');  % thr_mode=1 (manual) passes input 1
L('CollectiveSelect/1','MotorMixer/1'); L('AngularRateController/1','MotorMixer/2');
L('MotorMixer/3','SatFlag_z/1'); L('MotorMixer/1','SafetyFailsafe/1');
L('PilotSel/2','SafetyFailsafe/2'); L('PilotSel/3','SafetyFailsafe/3'); L('EstSel/5','SafetyFailsafe/4');
L('SafetyFailsafe/2','Failsafe_z/1'); L('Failsafe_z/1','FlightModeManagement/4');
L('SafetyFailsafe/1','MotorCmd_out/1');
L('AttitudeController/2','DiagBus/2'); L('AngularRateController/2','DiagBus/4');
L('AngularRateController/1','DiagBus/5'); L('MotorMixer/2','DiagBus/7'); L('MotorMixer/3','DiagBus/8');
L('AttitudeController/1','DiagBus/3'); L('CommandProcessing/1','DiagBus/1'); L('CollectiveSelect/1','DiagBus/6');
L('DiagBus/1','FCDiag_out/1');
add_block('simulink/Sources/Constant',[m '/zero_yaw_placeholder'],'Value','0','Position',[250 320 290 340]);
L('zero_yaw_placeholder/1','CommandProcessing/4');
annot(m,'PP DRONE FLIGHT CONTROLLER - SYSTEM ARCHITECTURE (Phase 1 skeleton: ports and wiring only)',[330 10],14);
annot(m,sprintf('GREEN = inner-loop stage (Phases 2-3)    ORANGE = later stage (stub, planned)\nFeedback paths: mixer saturation flag -> rate-PID anti-windup (via Unit Delay); failsafe state -> mode management.\nUnits SI | world ENU, body FRD | quaternion scalar-first body->ENU | motors FL,FR,RR,RL'),[330 730],10);
set_param(m,'ZoomFactor','fit'); save_system(m,fullfile(here,[m '.slx']));
print(['-s' m],'-dpng','-r110',fullfile(here,'..','..','..','reports','diagrams','fc_architecture.png'));
close_system(m,0);
%% ---------------- closed loop interface ----------------
m='PPDrone_ClosedLoop_Arch'; if bdIsLoaded(m), close_system(m,0); end
new_system(m); open_system(m);
B={'PilotInput',[40 120 200 200],{},{'PilotCmd',1},Bl;
   'FlightController',[320 100 540 240],{'PilotCmd',1;'SensorBus',1},{'MotorCmd',1;'FCDiag',1},Gr;
   'MotorPropellerPlant',[660 100 880 240],{'MotorCmd',1},{'thrust_N',4},Bl;
   'SixDofPhysics',[660 290 880 400],{'thrust_N',4},{'state_truth',17},Bl;
   'SimulatedSensors',[320 330 540 440],{'state_truth',17},{'SensorBus',1},Gy};
for i=1:size(B,1), mk(m,B{i,1},B{i,2},B{i,3},B{i,4},B{i,5},''); end
set_param([m '/PilotInput'],'Description','Stick source: scripted or live (pp_drone_sim)');
set_param([m '/MotorPropellerPlant'],'Description','ppdr.propulsion via ppdr.plant_step_flat (shared with MATLAB sim)');
set_param([m '/SixDofPhysics'],'Description','ppdr.rigid_body_rhs via ppdr.plant_step_flat (shared with MATLAB sim)');
L=@(a,b) add_line(m,a,b,'autorouting','smart');
L('PilotInput/1','FlightController/1'); L('FlightController/1','MotorPropellerPlant/1');
L('MotorPropellerPlant/1','SixDofPhysics/1'); L('SixDofPhysics/1','SimulatedSensors/1');
add_block('simulink/Sinks/Terminator',[m '/FCDiag_term'],'Position',[600 215 620 235]); L('FlightController/2','FCDiag_term/1');
L('SimulatedSensors/1','FlightController/2');
annot(m,'CLOSED-LOOP INTERFACE CHAIN: Pilot -> Flight Controller -> Motor Commands -> Motor/Propeller -> 6-DOF -> Sensors -> Flight Controller',[40 30],13);
annot(m,sprintf('Hardware swap points: SimulatedSensors -> real IMU/baro drivers (SensorBus); MotorCmd -> ESC output driver.\nBoth plant blocks are ONE call to ppdr.plant_step_flat (no second physics model). SixDofPhysics holds the 17-element state (Unit Delay) in Phase 4; FCDiag goes to logging.'),[40 470],10);
save_system(m,fullfile(here,[m '.slx']));
print(['-s' m],'-dpng','-r110',fullfile(here,'..','..','..','reports','diagrams','fc_closed_loop_interfaces.png'));
close_system(m,0);
end
function inb(m,n,p,t), add_block('simulink/Sources/In1',[m '/' n],'Position',p,'OutDataTypeStr',t); end
function outb(m,n,p), add_block('simulink/Sinks/Out1',[m '/' n],'Position',p); end
function annot(m,txt,pos,fs)
a=Simulink.Annotation(m,txt); a.Position=pos; a.FontSize=fs; a.FontWeight='bold';
end
function mk(m,name,pos,ins,outs,col,stage)
sub=[m '/' name]; add_block('built-in/Subsystem',sub,'Position',pos,'BackgroundColor',['[' num2str(col) ']']);
delete_line_all(sub); 
for i=1:size(ins,1)
  add_block('simulink/Sources/In1',[sub '/' ins{i,1}],'Position',[30 30+50*i 60 44+50*i]);
  add_block('simulink/Sinks/Terminator',[sub '/T_' ins{i,1}],'Position',[120 30+50*i 140 50+50*i]);
  add_line(sub,[ins{i,1} '/1'],['T_' ins{i,1} '/1']);
end
for i=1:size(outs,1)
  y=30+50*(size(ins,1)+i);
  if strcmp(outs{i,1},'StateEst') || strcmp(outs{i,1},'SensorBus') || strcmp(outs{i,1},'PilotCmd') || strcmp(outs{i,1},'MotorCmd') || strcmp(outs{i,1},'FCDiag')
     busobj=outs{i,1};
     add_block('simulink/Signal Routing/Bus Creator',[sub '/BC_' busobj],'Inputs','1','Position',[200 y 205 y+30]);
     els=evalin('base',[busobj '.Elements']); n=numel(els);
     set_param([sub '/BC_' busobj],'Inputs',num2str(n),'UseBusObject','on','BusObject',busobj,'Position',[200 y 205 y+10*n]);
     for j=1:n
        add_block('simulink/Sources/Constant',[sub '/c_' busobj num2str(j)],'Value',['zeros(' num2str(els(j).Dimensions) ',1)'],'Position',[120 y+10*(j-1) 150 y+10*(j-1)+8]);
        hl=add_line(sub,['c_' busobj num2str(j) '/1'],['BC_' busobj '/' num2str(j)]); set_param(hl,'Name',els(j).Name);
     end
     add_block('simulink/Sinks/Out1',[sub '/' outs{i,1}],'Position',[260 y 290 y+14],'OutDataTypeStr',['Bus: ' busobj]);
     add_line(sub,['BC_' busobj '/1'],[outs{i,1} '/1']);
  else
     add_block('simulink/Sources/Constant',[sub '/c_' outs{i,1}],'Value',['zeros(' num2str(outs{i,2}) ',1)'],'Position',[120 y 150 y+20]);
     add_block('simulink/Sinks/Out1',[sub '/' outs{i,1}],'Position',[260 y 290 y+14],'PortDimensions',num2str(outs{i,2}));
     add_line(sub,['c_' outs{i,1} '/1'],[outs{i,1} '/1']);
  end
end
set_param(sub,'ContentPreviewEnabled','off');
if ~isempty(stage), set_param(sub,'Description',['Stage: ' stage]); end
end
function delete_line_all(sub)
b=find_system(sub,'SearchDepth',1,'Type','Block'); 
for i=1:numel(b), if ~strcmp(b{i},sub), delete_block(b{i}); end, end
end
