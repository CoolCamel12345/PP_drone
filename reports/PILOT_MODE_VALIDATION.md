# Pilot Mode Validation (2026-12-20)

**Scope:** simulation only. The interactive simulator (`pp_drone_sim`) and the scripted checks (`run_pilot_validation`) use the same `ppdr.sim_step` path as Scenario mode. Sticks create controller references; the cascaded PIDs, mixer, motor lag, saturation and 6-DOF dynamics are unchanged. Plant values are assumptions and propulsion is the 4S/1606 reference table; none of this is aircraft evidence.

Reproduce: `cd Simulation/MATLAB; matlab -batch "addpath(genpath(pwd)); run_pilot_validation"`. Artefacts: `reports/pilot_validation/plot_*.png`, `checks.csv`, `ui_pilot_mode.png`, `ui_scenario_mode.png`.

| # | Manoeuvre (scripted sticks) | Verified against first principles | Result |
|---|---|---|---|
| 1 | Hover, neutral sticks | drift < 1 cm; thrust = m g; tilt < 0.1 deg; with placeholder sensor noise on: altitude std and tilt bounded, controller sees MEAS != TRUE | pass |
| 2 | Climb / descend (throttle +/-0.5, 3 s) | rate = shape(0.5) x 1.0 m/s = 0.373 m/s within 10 %; vz returns to 0 on release; tilt < 1 deg | pass |
| 3 | Forward / backward (pitch +/-0.5) | speed = shape x vmax x kv/(kv+c/m) = 0.486 m/s (P-velocity-loop droop from drag, within 5 %); cross-track < 0.05 m/s; nose-down while moving forward; stops and holds (< 2 cm drift) after release | pass |
| 4 | Lateral (roll right 0.5) | moves toward -Y (nose east, right wing south) at the droop-corrected speed; roll > 0 (right wing down); no forward leakage | pass |
| 5 | Yaw (0.5 for 2 s) | rate = shape x 90 deg/s = 33.6 deg/s, angle gained within 15 %; altitude held; roll/pitch coupling < 0.5 deg; heading holds after release | pass |
| 6 | Combined (climb + fwd + right + yaw), then neutral | no motor saturation; tilt below stick limit; stabilises (speed < 0.05 m/s, attitude < 0.3 deg) 8 s after release | pass |
| 7 | Heading frame (yaw ~90 deg, then forward) | velocity direction matches the nose direction, cos > 0.98 | pass |
| 8 | Angle mode, pitch 0.5 | pitch = -7.5 deg; forward accel = g tan(pitch) - (c/m) v within 7 %; attitude levels on release; keeps coasting (drag only), as a real self-level quad would | pass |
| 9 | Takeoff from ground and landing | sits on ground, climbs, lands, touchdown speed reported | pass |
| 10 | Manual collective | altitude loop bypassed: collective = stick; climbs when raised above hover command | pass |

44 of 44 checks pass. Findings from this work: (1) the position loop ignored heading (fixed, see SCENARIO_FINDINGS section 6); (2) the velocity-command loop is P-only, so steady speed is below command by kv/(kv+c/m) (about 13 %); documented, not hidden (an integrator could be added); (3) with ground idle the yaw/roll/pitch sticks are ignored, since motors are off.

**GUI checks (run headless in MATLAB batch, screenshots via `exportapp`):** keyboard W/S/arrows/Space/Enter/R/Z drive the simulation and the start / pause / resume / reset state machine; Scenario mode plays `combined_step` to COMPLETE in real time; pilot, sensor-noise and manual modes render correctly. Frame rate in batch mode is about 10 to 13 fps with the sim held to about 0.95 to 1.0x real time; on-screen mouse-drag on the stick pads and on-desktop responsiveness were **not** exercised, because no one was at the display.
