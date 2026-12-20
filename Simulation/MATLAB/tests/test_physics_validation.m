function tests = test_physics_validation
%TEST_PHYSICS_VALIDATION First-principles checks of geometry, signs, and frames.
% Expected values are derived by hand in the comments, not by calling the code
% under test. Simulation-internal consistency only; not aircraft validation.
%
% Conventions (INTERFACES.md): world ENU, body FRD, thrust along body -Z,
% motor order FL,FR,RR,RL. Level body->ENU attitude is 180 deg about body X,
% so at level: body forward -> east, body right -> SOUTH (-Y ENU), body down -> ENU down.
tests = functiontests(localfunctions);
end

function setupOnce(testCase)
addpath(fileparts(fileparts(mfilename('fullpath'))));
testCase.TestData.cfg = ppdr.default_config();
end

function testMotorGeometryFRDXLayout(testCase)
% X layout, FRD body (x fwd, y right). Expected positions, a = L/sqrt(2):
%   FL (+a,-a)  FR (+a,+a)  RR (-a,+a)  RL (-a,-a). All four must be distinct,
%   all at radius L, centroid at the origin (CG assumed at origin).
cfg = testCase.TestData.cfg; a = cfg.geometry.arm_length_m/sqrt(2);
expected = [a, a,-a,-a; -a, a, a,-a; 0,0,0,0];
verifyEqual(testCase, cfg.geometry.motor_positions_body_m, expected, 'AbsTol',1e-12, ...
    'Motor positions must match FL,FR,RR,RL of INTERFACES.md.');
end

function testYawReactionTorqueIsActive(testCase)
% Hand calc: reaction yaw moment = sum(-spin_k * kQ * T_k) about body Z, with
% spin = [+1;-1;+1;-1]. Thrust T on FL and RR only -> Mz = -2*kQ*T (nonzero).
cfg = testCase.TestData.cfg; T = 1;
[~,loads] = ppdr.rigid_body_rhs(level_state(), [T;0;T;0], cfg);
kQ = cfg.propulsion.yaw_moment_coefficient_m;
verifyEqual(testCase, loads.moment_reaction_body_Nm(3), -2*kQ*T, 'AbsTol',1e-12, ...
    'Yaw reaction torque is not applied: check config field name vs rigid_body_rhs.');
end

function testMixerSignsMatchDynamics(testCase)
% Independent of controller gains: feed a unit roll/pitch/yaw effort through the
% configured mixer, convert to thrust (small-signal, 1 N per unit command about
% hover), and check the resulting body moment sign from the dynamics.
% Positive roll = right wing down (+p about body X), positive pitch = nose up,
% positive yaw = nose right (+r about body Z, FRD).
cfg = testCase.TestData.cfg; hoverT = 1;
M = cfg.controller.mixer_matrix;
names = {'roll','pitch','yaw'};
for ax = 1:3
    effort = zeros(3,1); effort(ax) = 0.1;
    dT = M*[0;effort];                     % per-motor command delta
    thrust = hoverT + dT;                  % 1 N/unit slope, adequate for sign
    [~,loads] = ppdr.rigid_body_rhs(level_state(), thrust, cfg);
    mom = loads.moment_total_body_Nm;
    verifyGreaterThan(testCase, mom(ax), 0, ...
        sprintf('Positive %s effort must give positive body moment about axis %d.',names{ax},ax));
    others = setdiff(1:3,ax);
    verifyLessThan(testCase, max(abs(mom(others))), 1e-9, ...
        sprintf('%s effort must not couple into other axes.',names{ax}));
end
end

function testLevelAttitudeFrameMapping(testCase)
% q=[0;1;0;0] is a 180 deg rotation about X: (x,y,z)->(x,-y,-z).
% Thrust along body -Z (up) therefore maps to ENU +Z; body right maps to ENU -Y.
cfg = testCase.TestData.cfg;
[~,loads] = ppdr.rigid_body_rhs(level_state(), ones(4,1), cfg);
verifyEqual(testCase, loads.force_thrust_enu_N, [0;0;4], 'AbsTol',1e-12);
end

function testPositiveRollTiltsThrustTowardBodyRight(testCase)
% +10 deg roll about body X (right wing down) tilts thrust toward body +Y
% (right) = ENU -Y at level heading. Expected ENU thrust y = -sin(10deg)*sumT.
cfg = testCase.TestData.cfg; phi = deg2rad(10);
s = level_state();
s.q_wxyz = qmul([0;1;0;0],[cos(phi/2); sin(phi/2); 0; 0]);   % level, then roll about body X
[~,loads] = ppdr.rigid_body_rhs(s, ones(4,1), cfg);
verifyEqual(testCase, loads.force_thrust_enu_N(2), -sin(phi)*4, 'AbsTol',1e-12);
verifyEqual(testCase, loads.force_thrust_enu_N(3),  cos(phi)*4, 'AbsTol',1e-12);
end

function testPositivePitchTiltsThrustBackward(testCase)
% +10 deg pitch (nose up) about body Y tilts thrust toward body -X (aft) = ENU -X.
cfg = testCase.TestData.cfg; th = deg2rad(10);
s = level_state();
s.q_wxyz = qmul([0;1;0;0],[cos(th/2); 0; sin(th/2); 0]);
[~,loads] = ppdr.rigid_body_rhs(s, ones(4,1), cfg);
verifyEqual(testCase, loads.force_thrust_enu_N(1), -sin(th)*4, 'AbsTol',1e-12);
end

function testControllerAttitudeExtractionAtLevelAndRoll(testCase)
% Controller must read level as zero roll/pitch, and +10 deg body roll as +10 deg.
cfg = testCase.TestData.cfg; phi = deg2rad(10);
ref = struct('position_m',[0;0;0],'yaw_rad',0);
[~,~,d0] = ppdr.controller_step(ref, level_state(), struct(), cfg, cfg.simulation.dt_s);
verifyEqual(testCase, d0.attitude_rad, zeros(3,1), 'AbsTol',1e-12);
s = level_state(); s.q_wxyz = qmul([0;1;0;0],[cos(phi/2); sin(phi/2); 0; 0]);
[~,~,d1] = ppdr.controller_step(ref, s, struct(), cfg, cfg.simulation.dt_s);
verifyEqual(testCase, d1.attitude_rad, [phi;0;0], 'AbsTol',1e-12);
end

function testLateralCommandDirectionNorthAndEast(testCase)
% Physical expectation: a position reference to the north (+Y ENU) or east (+X ENU)
% must make the aircraft translate that way, not away. Closed-loop, 4 s.
cfg = testCase.TestData.cfg; cfg.simulation.duration_s = 4;
labels = {'east','north'};
for dir = 1:2
    sc = ppdr.default_scenario('hover');
    ref = [0;0;1]; ref(dir) = 0.3; sc.reference_position_m = ref;
    r = run_demo(cfg,false,sc);
    verifyGreaterThan(testCase, r.position_m(end,dir), 0, ...
        sprintf('Aircraft moved away from the commanded %s reference.',labels{dir}));
    verifyLessThan(testCase, max(abs(r.position_m(:,dir))), 1.0, 'Lateral response diverged.');
end
end

function testLoggedEulerAnglesAreLevelRelative(testCase)
% A level hover must log roll ~ 0, not +/-180 deg.
cfg = testCase.TestData.cfg; cfg.simulation.duration_s = 0.05;
r = run_demo(cfg,false,ppdr.default_scenario('hover'));
verifyLessThan(testCase, abs(r.euler_rad(1,1)), deg2rad(1), ...
    'run_demo logs raw body-to-ENU Euler angles; level shows ~180 deg roll.');
end

function testRotationMatrixIsProper(testCase)
% Quaternion -> rotation: |det|=1 and orthonormal for arbitrary attitude, via the
% thrust vector length: |R*[0;0;-T]| must equal T.
cfg = testCase.TestData.cfg; q = [0.3;-0.5;0.7;0.2]; q = q/norm(q);
s = level_state(); s.q_wxyz = q;
[~,loads] = ppdr.rigid_body_rhs(s, [1;1;1;1], cfg);
verifyEqual(testCase, norm(loads.force_thrust_enu_N), 4, 'AbsTol',1e-12);
end

function s = level_state()
s = struct('position_m',[0;0;0],'velocity_mps',[0;0;0], ...
    'q_wxyz',[0;1;0;0],'omega_body_radps',[0;0;0],'motor_rpm',zeros(4,1));
end

function q = qmul(a,b)
q = [a(1)*b(1)-dot(a(2:4),b(2:4)); a(1)*b(2:4)+b(1)*a(2:4)+cross(a(2:4),b(2:4))];
end
