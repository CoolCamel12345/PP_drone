function build_system_composer()
%BUILD_SYSTEM_COMPOSER Control-loop schematic of the PP Drone flight controller (System Composer).
% Architecture view only (components, ports, connectors, stereotype properties).
% The executable Simulink implementation is built in later phases. Layout is set
% by hand (arrangeSystem is unreliable in batch).
here = fileparts(mfilename('fullpath')); oldDir = cd(here); c0 = onCleanup(@() cd(oldDir));
mdl = 'PPDrone_ControlLoop_SysComposer'; pf = 'PPDroneFCProfile';
for n = {mdl}, if bdIsLoaded(n{1}), close_system(n{1},0); end, end
warning('off','MATLAB:DELETE:FileNotFound'); delete([mdl '.slx']); delete([pf '.xml']);
try, systemcomposer.profile.Profile.closeAll; catch, end
prof = systemcomposer.createProfile(pf);
SN = {'FCInner','FCLater','FCExisting','FCSensor'};
SC = {[0.78 0.93 0.78],[1 0.85 0.6],[0.75 0.86 0.97],[0.88 0.88 0.88]};
for q=1:4
  st = addStereotype(prof,SN{q},'AppliesTo','Component');
  addProperty(st,'Role','Type','string'); addProperty(st,'Stage','Type','string');
  addProperty(st,'MatlabReference','Type','string'); addProperty(st,'Status','Type','string');
  st.ElementStyle.Color = round(SC{q}*255);
end
save(prof,here);
m = systemcomposer.createModel(mdl); applyProfile(m,pf); arch = m.Architecture;
G='FCInner'; O='FCLater'; B='FCExisting'; Y='FCSensor';
% name, x,y,w,h, colour, ins, outs, role, stage, reference
C = {
 'PilotInput',            [ 30 200 150 110], B, {}, {'sticks','mode_switches','arm_kill'}, 'RC sticks/switches (scripted or live GUI)','Source','ppdr.pilot_mapping (inputs)';
 'FlightModeManagement',  [250  20 170 110], O, {'mode_switches','failsafe_active'}, {'mode_flags'}, 'Selects angle/velocity and altitude/manual modes','Later stage','ppdr.pilot_mapping (mode logic)';
 'CommandProcessing',     [250 200 170 130], G, {'sticks','mode_switches'}, {'att_cmd','manual_collective','climb_cmd'}, 'Stick shaping, references, yaw-ref integrator','Inner-loop stage','ppdr.pilot_mapping';
 'AltitudeController',    [500  20 170 110], O, {'climb_cmd','alt_est'}, {'collective_alt'}, 'Altitude PID to collective','Later stage','ppdr.controller_step (pid_altitude)';
 'CollectiveSelect',      [500 160 170  90], G, {'manual_collective','collective_alt','mode_flags'}, {'collective'}, 'Manual vs altitude-hold collective','Inner-loop stage','ppdr.controller_step (throttle_mode)';
 'AttitudeController',    [500 300 170 110], G, {'att_cmd','att_est'}, {'rate_ref'}, 'Attitude P to rate reference, yaw wrap, rate limit','Inner-loop stage','ppdr.controller_step (attitude P)';
 'AngularRateController', [750 300 180 130], G, {'rate_ref','omega_est','sat_flag'}, {'rate_effort'}, 'Rate PID x3, filtered D, anti-windup','Inner-loop stage','ppdr.controller_step (pid)';
 'MotorMixer',            [1000 230 170 130], G, {'collective','rate_effort'}, {'u_cmd','sat_flag'}, 'Mix [collective, roll, pitch, yaw] to 4 motors, saturate','Inner-loop stage','ppdr.controller_step (mixer)';
 'SafetyFailsafe',        [1240 230 170 130], G, {'u_cmd','arm_kill','state_valid'}, {'motor_cmd','failsafe_active'}, 'Arm gate, kill, invalid-state cut','Inner-loop stage (arm gate)','ppdr.sim_step (arm gate)';
 'MotorPropeller6DOFPlant',[1480 230 190 130], B, {'motor_cmd'}, {'true_state'}, 'Motor lag, propeller table, 6-DOF rigid body','Existing physics (shared)','ppdr.plant_step';
 'SimulatedSensors',      [1000 480 170 110], Y, {'true_state'}, {'sensor_bus'}, 'Gyro, baro, position/velocity (ideal by default)','Existing (replace with hardware)','ppdr.sensors_step';
 'StateEstimation',       [ 500 480 180 130], G, {'sensor_bus'}, {'att_est','omega_est','alt_est','state_valid'}, 'Ideal-state bypass now; complementary filter later','Inner-loop stage (bypass)','ppdr.controller_step (quaternion to Euler)'};
cmp = struct();
for k=1:size(C,1)
  nm = C{k,1}; c = addComponent(arch,nm); applyStereotype(c,[pf '.' C{k,3}]); sn=C{k,3};
  setProperty(c,[pf '.' sn '.Role'],C{k,6}); setProperty(c,[pf '.' sn '.Stage'],C{k,7});
  setProperty(c,[pf '.' sn '.MatlabReference'],C{k,8});
  setProperty(c,[pf '.' sn '.Status'],'Architecture only (not yet implemented in Simulink)');
  for i=1:numel(C{k,4}), addPort(c.Architecture,C{k,4}{i},'in'); end
  for i=1:numel(C{k,5}), addPort(c.Architecture,C{k,5}{i},'out'); end
  p=C{k,2}; set_param(c.SimulinkHandle,'Position',[p(1) p(2) p(1)+p(3) p(2)+p(4)]);
  cmp.(nm)=c;
end
gp=@(c,n) getPort(cmp.(c),n);
W = {
 'PilotInput','sticks','CommandProcessing','sticks'
 'PilotInput','mode_switches','CommandProcessing','mode_switches'
 'PilotInput','mode_switches','FlightModeManagement','mode_switches'
 'PilotInput','arm_kill','SafetyFailsafe','arm_kill'
 'FlightModeManagement','mode_flags','CollectiveSelect','mode_flags'
 'CommandProcessing','att_cmd','AttitudeController','att_cmd'
 'CommandProcessing','manual_collective','CollectiveSelect','manual_collective'
 'CommandProcessing','climb_cmd','AltitudeController','climb_cmd'
 'AltitudeController','collective_alt','CollectiveSelect','collective_alt'
 'CollectiveSelect','collective','MotorMixer','collective'
 'AttitudeController','rate_ref','AngularRateController','rate_ref'
 'AngularRateController','rate_effort','MotorMixer','rate_effort'
 'MotorMixer','sat_flag','AngularRateController','sat_flag'
 'MotorMixer','u_cmd','SafetyFailsafe','u_cmd'
 'SafetyFailsafe','motor_cmd','MotorPropeller6DOFPlant','motor_cmd'
 'SafetyFailsafe','failsafe_active','FlightModeManagement','failsafe_active'
 'MotorPropeller6DOFPlant','true_state','SimulatedSensors','true_state'
 'SimulatedSensors','sensor_bus','StateEstimation','sensor_bus'
 'StateEstimation','att_est','AttitudeController','att_est'
 'StateEstimation','omega_est','AngularRateController','omega_est'
 'StateEstimation','alt_est','AltitudeController','alt_est'
 'StateEstimation','state_valid','SafetyFailsafe','state_valid'};
for k=1:size(W,1), connect(gp(W{k,1},W{k,2}),gp(W{k,3},W{k,4})); end
txt=sprintf(['PP DRONE FLIGHT CONTROL LOOP (System Composer schematic)\n' ...
 'Green = inner-loop stage | Orange = later stage | Blue = existing physics/pilot | Grey = sensors (swap for hardware)\n' ...
 'Feedback: MotorMixer sat_flag -> rate anti-windup (one-step delay); failsafe_active -> mode management; state estimate -> controllers.\n' ...
 'SI units, world ENU, body FRD. Click a component and open the Property Inspector for Role / Stage / MatlabReference.']);
a=Simulink.Annotation(mdl,txt); a.Position=[30 640]; a.FontSize=11; a.FontWeight='bold';
save_system(mdl,fullfile(here,[mdl '.slx']));
print(['-s' mdl],'-dpng','-r110',fullfile(here,'..','..','..','reports','diagrams','fc_system_composer.png'));
close_system(mdl,0);
end
