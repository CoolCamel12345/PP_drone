function buses = fc_define_buses()
%FC_DEFINE_BUSES Interface contracts of the PP Drone flight controller (Simulink.Bus).
% Units SI. World ENU, body FRD, quaternion scalar-first body->ENU, motor order
% FL,FR,RR,RL. These buses are the ONLY coupling between the flight controller and
% the rest of the world, so the sim sensors/motors can later be swapped for hardware.
defs = {
 'PilotCmd', { ...
   'sticks',        4, 'throttle[0..1 manual | -1..1 climb], roll, pitch, yaw sticks, normalised';
   'arm',           1, 'arm switch (0/1)';
   'kill',          1, 'kill switch (0/1), forces motors off';
   'flight_mode',   1, 'uint8-valued: 0 angle, 1 velocity';
   'thr_mode',      1, 'uint8-valued: 0 altitude-hold, 1 manual collective'};
 'SensorBus', { ...
   'gyro_radps',    3, 'body-rate gyro, FRD [rad/s]';
   'accel_mps2',    3, 'specific force, FRD [m/s^2] (reserved for estimator)';
   'baro_alt_m',    1, 'barometric altitude above ground [m]';
   'pos_enu_m',     3, 'position, ENU [m] (sim/optical-flow/GPS stand-in)';
   'vel_enu_mps',   3, 'velocity, ENU [m/s]';
   'q_sim_wxyz',    4, 'SIM-ONLY ideal attitude quaternion (estimator bypass)'};
 'StateEst', { ...
   'q_wxyz',        4, 'attitude quaternion body->ENU';
   'euler_rad',     3, 'level-relative roll,pitch,yaw [rad]';
   'omega_radps',   3, 'body rates FRD [rad/s]';
   'pos_enu_m',     3, 'position ENU [m]';
   'vel_enu_mps',   3, 'velocity ENU [m/s]';
   'valid',         1, 'estimate valid flag'};
 'MotorCmd', { ...
   'u',             4, 'normalised motor commands [0..1], order FL,FR,RR,RL';
   'armed',         1, 'armed flag after safety gating'};
 'FCDiag', { ...
   'att_ref_rad',   3, 'attitude reference roll,pitch,yaw';
   'att_err_rad',   3, 'attitude error';
   'rate_ref_radps',3, 'angular-rate reference';
   'rate_err_radps',3, 'angular-rate error';
   'rate_effort',   3, 'normalised roll,pitch,yaw effort (PID output)';
   'collective',    1, 'collective command';
   'u_raw',         4, 'mixer output before saturation';
   'sat_flag',      1, 'any motor command saturated'}};
buses = struct();
for i = 1:size(defs,1)
    els = defs{i,2}; n = size(els,1); e = Simulink.BusElement.empty(0,n);
    for j = 1:n
        e(j) = Simulink.BusElement; e(j).Name = els{j,1}; e(j).Dimensions = els{j,2};
        e(j).DataType = 'double'; e(j).Description = els{j,3};
    end
    b = Simulink.Bus; b.Elements = e; b.Description = defs{i,1};
    assignin('base', defs{i,1}, b); buses.(defs{i,1}) = b;
end
end
