# Session Handoff — PP Drone Simulation

**Purpose:** resume work without re-prompting the project. Read this first, then `PROJECT_STATUS.md`. Overwrite the "Current state" and "Next steps" sections at the end of every session.
**Last updated:** 2026-12-20

## What we are building
A physics-based simulation of the PP Drone quadcopter that becomes a digital twin of the real aircraft, so flight behaviour can be designed, tuned and validated before and after building it. Educational: explain governing equations, assumptions, and simplified versus realistic models.

**Philosophy (project lead):** build the physics and control ourselves; use MATLAB/Simulink/System Composer/Control System Toolbox only to model, visualise, analyse and validate. Do not use toolbox functions as a substitute for understanding.

**Hard rules from the project lead**
- Use only installed products; never install or request more. Installed: MATLAB, Simulink, System Composer, UAV Toolbox, Control System Toolbox (R2026b). Not available: Aerospace, Simulink Control Design, Simscape, Simulink Coder, 3D Animation, any support package.
- Do not move or reorganise the repository. Code lives in `Simulation/MATLAB` (6-DOF model and tests) and `Simulation/Simulink` (roll-loop models); outputs in `reports/`.
- Never claim anything is validated or approved unless it was run and verified. Simulation results are internal consistency only, not aircraft evidence.
- Use real subagents only when work is genuinely parallel; never fabricate agent activity. Log launched agents in `agents/`.
- Do not invent hardware values; label placeholders. Do not edit `MISSION.md`, `REQUIREMENTS.md`, `TEST_PLAN.md`.
- Stop and report after each milestone.

**Priority order:** (1) validate/correct physics modules, (2) motor geometry, thrust balance, transforms, (3) reliable 6-DOF model, (4) simple altitude/attitude controller, (5) state-space and poles, (6) compare gains and transients, (7) integrate into Simulink, (8) visualisation and progressively realistic hardware.

## Key technical facts
- World frame ENU, body frame FRD, scalar-first quaternion body-to-ENU. Level attitude is `q=[0;1;0;0]` (180 deg about body X). At level, body right = ENU south (-Y).
- Motor order FL, FR, RR, RL; thrust along body -Z; spin signs `[1;-1;1;-1]`; reaction yaw = -spin*kQ*T.
- Positive roll = right wing down, so a north (+Y) reference needs negative roll.
- Propulsion data is a 1606 3900KV + 3016 prop on 4S reference, not the candidate 1404 3000KV on 3S. Model does not scale it.
- Mass 0.350 kg, arm 0.064 m, inertia, drag, 40 ms motor lag and all gains are assumptions.
- Run MATLAB: `/Applications/MATLAB_R2026b.app/bin/matlab -batch "..."` (not on PATH). Tests: `cd Simulation/MATLAB; matlab -batch "addpath(pwd); runtests('tests')"`. In MATLAB scripts, do not index with `{}` straight after `()`.
- MATLAB batch fails intermittently with licensing error 5013; wait and retry. A `matlab` MCP server is configured (Desktop mode) but its tools were not exposed in the 2026-12-20 background session; check again in a fresh interactive session.

## Current state (2026-12-20)
- MATLAB suite: 24 passed, 0 failed, including `tests/test_physics_validation.m` (first-principles checks).
- Four defects found and fixed this session: duplicated motor positions, yaw coefficient name mismatch (yaw torque was zero), wrong roll sign for north references (lateral loop was unstable), run_demo logging raw Euler angles.
- Roll-loop controller comparison done (gentle/baseline/aggressive): `reports/roll_controller_comparison.{png,csv}`.
- Diagram export: six of seven PNGs fine. `QuadRollArchitecture.slx` has all six components stacked at one position. The fix is in `build_quad_models.m` but is NOT yet applied to the saved model or re-exported (blocked by error 5013).
- No subagents are running. Nothing flown or built.

## Next steps
1. Apply the component layout to `QuadRollArchitecture.slx` (script in `build_quad_models.m`), save, re-run `export_diagrams`, check the PNG.
2. Project lead to confirm the roll-sign correction in `controller_step.m`.
3. Re-run the seven scenarios (`ppdr.default_scenario`) on the corrected model; re-check altitude tuning; review plots with the lead.
4. Then priorities 5 to 8: full-model state-space linearisation and poles, gain comparison, Simulink 6-DOF integration, visualisation, battery/ESC realism.
5. Hardware: ask for FC, mass, motor, prop, battery, ESC, IMU before any hardware-specific assumptions.
