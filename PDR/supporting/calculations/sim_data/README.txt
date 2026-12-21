Derived, decimated (every 5th sample = 10 ms) exports used for the simulation figures.
Full-rate source: reports/scenarios/scenario_results.mat (and log_*.csv at 10 ms) and Simulation/MATLAB (re-run).
run_<scenario>.csv columns: t_s, east_m, north_m, up_m, vx, vy, vz (m/s), roll_deg, pitch_deg, yaw_deg,
  roll_ref_deg, pitch_ref_deg, yaw_ref_deg, p, q, r (rad/s), u_FL,u_FR,u_RR,u_RL, rpm_FL..RL, thrust_FL..RL (N),
  battery_current_A, total_thrust_N, ref_east, ref_north, ref_up (m), ref_yaw_deg.
gs_comb_<set>.csv: t_s, east, north, up (m), roll, pitch, yaw (deg). gs_roll_<set>.csv: t_s, roll, pitch, yaw (deg).
pilot9.csv: t_s, east, north, up, vx, vy, vz, roll, pitch, yaw, u_FL..RL, tilt_deg (pilot take-off/landing run).
A_open/B_open: 16x16 / 16x4 hover linearisation; closed_poles_blocks.csv: block (1 pitch/x, 2 roll/y, 3 altitude, 4 yaw), Re, Im, zeta.
