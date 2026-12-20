function tests = test_propulsion
tests = functiontests(localfunctions);
end

function setupOnce(~)
matlabRoot = fileparts(fileparts(mfilename('fullpath')));
addpath(matlabRoot);
end

function testZeroCommand(testCase)
[cfg,~] = fixture();
out = ppdr.propulsion(zeros(4,1),zeros(4,1),14.8,cfg,0.1);
verifyEqual(testCase,out.target_rpm,zeros(4,1));
verifyEqual(testCase,out.total_thrust_N,0,'AbsTol',1e-12);
verifyEqual(testCase,out.total_current_A,0,'AbsTol',1e-12);
end

function testInterpolationAndFourMotorSum(testCase)
[cfg,~] = fixture();
out = ppdr.propulsion(0.5*ones(4,1),zeros(4,1),14.8,cfg,1e6);
verifyEqual(testCase,out.target_rpm,26363*ones(4,1),'AbsTol',1e-8);
verifyEqual(testCase,out.total_thrust_N,4*116*9.80665/1000,'AbsTol',1e-10);
verifyEqual(testCase,out.total_current_A,4*2.24,'AbsTol',1e-10);
end

function testLag(testCase)
[cfg,~] = fixture(); cfg.motor_dynamics.tau_s=0.2;
out = ppdr.propulsion(ones(4,1),zeros(4,1),14.8,cfg,0.2);
verifyEqual(testCase,out.motor_rpm_next,47913*(1-exp(-1))*ones(4,1),'AbsTol',1e-8);
verifyLessThan(testCase,out.motor_rpm_next(1),out.target_rpm(1));
end

function testRejectsCommandOutsideNormalizedRange(testCase)
[cfg,~] = fixture();
verifyError(testCase,@()ppdr.propulsion(1.01*ones(4,1),zeros(4,1),14.8,cfg,0.01), ...
    'ppdr:propulsion:InputRange');
end

function testNoRpmExtrapolation(testCase)
[cfg,~] = fixture();
verifyError(testCase,@()ppdr.propulsion(zeros(4,1),50000*ones(4,1),14.8,cfg,0), ...
    'ppdr:propulsion:RpmExtrapolation');
end

function [cfg,raw] = fixture()
raw=readmatrix(fullfile(fileparts(mfilename('fullpath')),'..','data','propulsion_reference_4s.csv'));
cfg.propulsion.throttle_percent=raw(:,1);
cfg.propulsion.rpm=raw(:,2);
cfg.propulsion.thrust_N=raw(:,3)*9.80665/1000;
cfg.propulsion.current_A=raw(:,4);
cfg.propulsion.reference_voltage_V=14.8;
cfg.motor_dynamics.tau_s=0.1;
end
