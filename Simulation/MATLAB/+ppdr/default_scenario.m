function s = default_scenario(name)
%DEFAULT_SCENARIO Repeatable simulation-only test cases for run_demo.
if nargin < 1, name='hover'; end
base = struct('name',name,'mode','closed_loop', ...
    'initial_position_m',[0;0;0], 'initial_velocity_mps',[0;0;0], ...
    'initial_q_wxyz',[0;1;0;0], 'initial_omega_body_radps',[0;0;0], ...
    'reference_position_m',[0;0;1], 'reference_yaw_rad',0, ...
    'command_step_time_s',Inf,'step_reference_position_m',[0;0;1], ...
    'step_reference_yaw_rad',0,'disturbance_time_s',Inf, ...
    'disturbance_velocity_enu_mps',[0;0;0], ...
    'disturbance_omega_body_radps',[0;0;0], ...
    'motor_command_low',zeros(4,1),'motor_command_high',0.3*ones(4,1), ...
    'start_at_hover',false);
switch lower(name)
    case 'motor_step'
        s=base; s.mode='open_loop_motor_step'; s.reference_position_m=[0;0;0];
        s.command_step_time_s=1.0; s.motor_command_low=0.1*ones(4,1);
        s.motor_command_high=0.6*ones(4,1);
    case 'hover'
        s=base;
    case {'roll_disturbance','pitch_disturbance'}
        s=base; s.disturbance_time_s=2.0; s.start_at_hover=true;
        if strcmpi(name,'roll_disturbance')
            s.disturbance_omega_body_radps=[0.25;0;0];
        else
            s.disturbance_omega_body_radps=[0;0.25;0];
        end
    case 'yaw_command'
        s=base; s.command_step_time_s=2.0; s.step_reference_yaw_rad=deg2rad(20); s.start_at_hover=true;
    case 'altitude_disturbance'
        s=base; s.disturbance_time_s=2.0; s.start_at_hover=true;
        s.disturbance_velocity_enu_mps=[0;0;-0.25];
    case 'combined_step'
        s=base; s.command_step_time_s=2.0; s.start_at_hover=true;
        s.step_reference_position_m=[0.25;0.25;1.2];
        s.step_reference_yaw_rad=deg2rad(15);
    otherwise
        error('PPDR:UnknownScenario','Unknown scenario: %s',name);
end
end
