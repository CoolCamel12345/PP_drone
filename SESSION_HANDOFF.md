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

## Current state (2026-12-20, end of scenario re-run session)

- MATLAB suite: 24 passed, 0 failed. Seven scenarios re-run via `run_all_scenarios` (55 internal checks pass); outputs in `reports/scenarios/`.
- Defects found this session and fixed: v1 gains unstable (lateral +0.054 1/s, yaw +0.035 1/s), altitude loop ~3 % gain margin, scenario initial conditions ignored by `run_demo`, no ground plane. Gain set v2 is in `default_config.m` (proposed as DD-011). `angular_damping_Nm_per_radps` is defined but never applied by `rigid_body_rhs` (left as is, lead decision needed).
- New scripts in `Simulation/MATLAB`: `run_all_scenarios`, `analyze_linear_model` (numerical Jacobian of the implemented loop + hand-derived lateral model), `analyze_open_loop_plant` (16-state A,B with hand checks), `compare_full_controllers` (v1/gentle/baseline v2/aggressive).
- Simulink: `QuadRollArchitecture.slx` layout fixed (components in signal-flow order, connectors re-created), diagrams re-exported, roll comparison unchanged.
- Documents: `reports/SCENARIO_FINDINGS.md`, `reports/SIMULATION_READINESS_ASSESSMENT.md`. Verdict: internally consistent, not validated; wrong propulsion hardware data, no sensor/ESC model.
- MATLAB MCP: tools are exposed but cannot reach MATLAB ("no valid MATLAB environments found"); the MCP server toolbox installed (`--setup-matlab`) but the running MATLAB did not see `shareMATLABSession` and the user chose to abandon it. All MATLAB work uses `/Applications/MATLAB_R2026b.app/bin/matlab -batch`, which worked reliably this session (no 5013 errors).
- **Interactive simulator built (same session):** `Simulation/MATLAB/pp_drone_sim.m` plus `+ppdr/{sim_init,sim_events,sim_step,sensors_step,pilot_mapping,telemetry_sample,pilot_run}.m`; `run_demo` now calls `sim_step` (bit-identical). `controller_step` gained optional reference modes (angle / velocity / manual collective) and P/I/D diagnostics. New defect fixed: position loop ignored heading (unstable at large yaw). `run_pilot_validation` 44/44, scenarios 55/55, tests 24/24. Docs: `reports/PILOT_MODE_VALIDATION.md`, `SCENARIO_FINDINGS.md` section 6. Launch: `cd Simulation/MATLAB; addpath(genpath(pwd)); pp_drone_sim`.
- Not exercised: mouse-drag on the on-screen sticks and on-desktop frame rate (GUI tested in `matlab -batch` with `exportapp` screenshots, about 10 to 13 fps). Simulink Dashboard not used (no 6-DOF Simulink model).
- **Simulink flight controller, Phase 1 done:** `Simulation/Simulink/fc/{fc_define_buses,build_architecture}.m` build `PPDrone_FlightController_Arch.slx` (8 subsystems, buses, feedback paths) and `PPDrone_ClosedLoop_Arch.slx` (both compile; stubs). `ppdr.plant_step`/`plant_step_flat` extracted (single physics path, bit-identical). Plan and gates: `reports/FLIGHT_CONTROLLER_ARCHITECTURE.md` (DD-013, approved). Lead decisions 2026-12-20: gain set v2 accepted; roll-sign convention kept; angular damping not modelled and parameter removed (DD-014); System Composer control-loop schematic built (`fc/build_system_composer.m`). Next: Phase 2, T1 controller-only and T2 closed-loop equivalence against MATLAB.
- **Mechanical concept sprint done (2026-12-20):** `Mechanical/` holds four concepts (A to D) as Blender models/renders and FreeCAD masters; start at `Mechanical/README.md`. DD-015 proposes Concept B (awaiting lead approval). Blender and FreeCAD layouts differ in detail and must be reconciled. Simulink Phase 2 (controller reproduction) is still the next simulation task.
- **PDR package built (2026-12-20):** `PDR/` holds a 45-slide PPTX, an independently rendered PDF, a BOM workbook, 11 diagrams, Blender renders and supporting calculations; start at `PDR/README.md`. Recommendation: ready to proceed with conditions (Concept B baseline, about $175 stage-1 purchase, fit-check prints). Findings: simulation plant (350 g, 4S/1606 table) does not match the build (137-178 g, 1404 on 3S) (R-02); expected delivered cost about $323 vs $300 target; prop retention, thrust margin, AIO outline unverified; no structural analysis. Commits `be76858`, `fb7a88e` and the PDR commit are local and unpushed.
- **PDR mechanical expansion (2026-12-20):** deck now 80 slides: printed-part drawings (appendix B1-B8, `PDR/PP_Drone_B_Part_Drawings.pdf`), modularity, electronics-integration renders/overlays (slides 31-38). New findings: M2 motor-screw access blocked, M3 bolts under motor, battery rail gap 1.0 mm/side vs 3 mm param (R-17, R-18). Drawings use the FreeCAD master; the older renders/CG describe the Blender layout (R-14, lead decision pending). A full FreeCAD assembly build (`Mechanical/Concept_B_CAD/`) was started by a subagent; if it changes the part set, regenerate drawings from it.
- No subagents are running except possibly concept-b-cad-engineer (check `agents/`). Nothing flown or built.

## Next steps
-2. Project lead reviews the PDR (`PDR/PP_Drone_PDR.pptx`; check it in PowerPoint/Keynote), decides the budget question and DD-015, then approves or amends the staged first purchase. Re-baseline the simulation to the real mass, inertia and propulsion data (R-02).
-1. Simulink flight controller Phase 2: build inner loops from standard blocks, validate equivalence (T1, T2), document differences before Phase 3/4.
0. Project lead flies `pp_drone_sim` by hand and reports issues (stick feel, frame rate, layout).
1. Project lead reviews the readiness assessment, DD-011, the roll-sign convention, and the angular-damping decision.
2. Add sensor model, multi-rate controller, motor/ESC and battery-sag model; Monte-Carlo stability under parameter spread.
3. Hardware: ask for FC, mass, motor, prop, battery, ESC, IMU; replace the 4S/1606 table with matched 3S/1404 data and re-derive gains with `analyze_linear_model`.
4. Full-model Simulink 6-DOF cross-check. Blender integration is deferred until the simulation is right (project-lead instruction).


## Next steps (2026-12-20)
- Project lead: confirm Concept_B_CAD as the single Concept B master (R-14, proposed only); review design changes in Mechanical/Concept_B_CAD/docs/DESIGN_CHANGES.md.
- Regenerate PDR part drawings and integration renders against Concept_B_CAD; resolve access issues (R-17) and thrust margin (R-19).
- Fit-check prints: CB01, CB02, CB03, CB05, CB06, CB08, CB09. Needs engineering first: CB04 arm, CB07 strut.

## Next steps after the lightweight variant
- Regenerate renders, drawings, BOM and PDR slides for `Concept_B_CAD_LW`; stress/print checks on 1.2-1.6 mm ribs; fit-check print; re-baseline simulation mass (R-02, R-19). In FreeCAD, run `scripts/gui_finish_assembly.py` in the GUI after any headless rebuild (restores joint views, visibility, props).
