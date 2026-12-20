function tests = test_dynamics_and_controller
tests = functiontests(localfunctions);
end

function setupOnce(testCase)
matlabRoot = fileparts(fileparts(mfilename('fullpath')));
addpath(matlabRoot);
testCase.TestData.matlabRoot = matlabRoot;
end

function testLevelHoverEquilibrium(testCase)
cfg=ppdr.default_config(); s=level_state();
each=cfg.vehicle.mass_kg*cfg.env.gravity_mps2/4;
[d,loads]=ppdr.rigid_body_rhs(s,each*ones(4,1),cfg);
verifyEqual(testCase,d.velocity_mps,[0;0;0],'AbsTol',1e-10);
verifyEqual(testCase,d.omega_body_radps,[0;0;0],'AbsTol',1e-12);
verifyEqual(testCase,loads.moment_arm_body_Nm,[0;0;0],'AbsTol',1e-12);
end

function testFrontLeftForceMomentSigns(testCase)
cfg=ppdr.default_config(); s=level_state();
T=1; thrust=[T;0;0;0];
[~,loads]=ppdr.rigid_body_rhs(s,thrust,cfg);
a=cfg.geometry.arm_length_m/sqrt(2);
verifyEqual(testCase,loads.moment_arm_body_Nm,[a*T;a*T;0],'AbsTol',1e-12);
end

function testQuaternionKinematics(testCase)
cfg=ppdr.default_config(); s=level_state(); s.omega_body_radps=[1;0;0];
s.q_wxyz=[1;0;0;0]; % Isolate quaternion derivative convention from level-frame mapping.
[d,~]=ppdr.rigid_body_rhs(s,zeros(4,1),cfg);
verifyEqual(testCase,d.q_wxyz,[0;0.5;0;0],'AbsTol',1e-12);
end

function testZeroErrorControllerOutput(testCase)
cfg=ppdr.default_config(); s=level_state();
ref=struct('position_m',[0;0;0],'yaw_rad',0);
[u,~,diag]=ppdr.controller_step(ref,s,struct(),cfg,cfg.simulation.dt_s);
verifyEqual(testCase,u,cfg.controller.hover_command*ones(4,1),'AbsTol',1e-12);
verifyEqual(testCase,diag.rate_error_radps,zeros(3,1),'AbsTol',1e-12);
end

function testNorthReferenceRollMix(testCase)
cfg=ppdr.default_config(); s=level_state();
ref=struct('position_m',[0;0.3;0],'yaw_rad',0);
[u,~,~]=ppdr.controller_step(ref,s,struct(),cfg,cfg.simulation.dt_s);
% North (+Y ENU) reference needs NEGATIVE roll (thrust toward north = body left),
% so right-side motors (FR,RR) are raised: u(2)>u(1), u(3)>u(4).
verifyGreaterThan(testCase,u(2),u(1));
verifyGreaterThan(testCase,u(3),u(4));
verifyGreaterThanOrEqual(testCase,min(u),0);
verifyLessThanOrEqual(testCase,max(u),1);
end

function testShortIntegratedSimulation(testCase)
cfg=ppdr.default_config(); cfg.simulation.duration_s=0.05;
results=run_demo(cfg,false,ppdr.default_scenario('hover'));
verifyEqual(testCase,size(results.position_m,2),3);
verifyEqual(testCase,size(results.motor_rpm,2),4);
verifyTrue(testCase,all(isfinite(results.position_m(:))));
verifyTrue(testCase,all(isfinite(results.motor_rpm(:))));
end

function testNumericalFinitenessOverFiveSeconds(testCase)
cfg=ppdr.default_config(); cfg.simulation.duration_s=5;
results=run_demo(cfg,false,ppdr.default_scenario('hover'));
verifyTrue(testCase,all(isfinite(results.position_m(:))));
verifyTrue(testCase,all(isfinite(results.q_wxyz(:))));
verifyTrue(testCase,all(isfinite(results.omega_body_radps(:))));
verifyTrue(testCase,all(isfinite(results.motor_rpm(:))));
end

function testHoverAltitudeConverges(testCase)
cfg=ppdr.default_config(); cfg.simulation.duration_s=50;
results=run_demo(cfg,false,ppdr.default_scenario('hover'));
holdWindow=results.time_s>=20;
verifyLessThanOrEqual(testCase,max(abs(results.position_m(holdWindow,3)-1)),0.03);
verifyLessThanOrEqual(testCase,abs(results.velocity_mps(end,3)),0.01);
end

function testScenarioCatalog(testCase)
names={'motor_step','hover','roll_disturbance','pitch_disturbance', ...
    'yaw_command','altitude_disturbance','combined_step'};
for k=1:numel(names)
    s=ppdr.default_scenario(names{k});
    verifyEqual(testCase,s.name,names{k});
    verifyEqual(testCase,numel(s.reference_position_m),3);
end
end

function s=level_state()
s=struct('position_m',[0;0;0],'velocity_mps',[0;0;0], ...
    'q_wxyz',[0;1;0;0],'omega_body_radps',[0;0;0], ...
    'motor_rpm',zeros(4,1));
end
