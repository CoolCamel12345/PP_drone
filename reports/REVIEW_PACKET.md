# Review Packet — project-lead decisions (2026-12-20)

**Decided:** 1 approved; 2 accepted; 3 keep convention; 4 not modelled and parameter removed (DD-014); 5 yes, System Composer schematic built (`reports/diagrams/fc_system_composer.png`). Original checklist kept below for the record.

Read in this order. Each decision is **proposed** until you mark it. Simulation only; nothing is flight-validated.

## 1. Approve or reject: Simulink flight-controller architecture (DD-013)
- Look at: `reports/diagrams/fc_architecture.png` (system diagram) and `reports/diagrams/fc_closed_loop_interfaces.png` (pilot → controller → motors → plant → sensors)
- Read: `reports/FLIGHT_CONTROLLER_ARCHITECTURE.md` (sections 2 to 5: architecture, interfaces, physics link, plan)
- Question: is the eight-subsystem split, the bus set, and the phase plan what you want?
- Decision: [ ] Approve, proceed to Phase 2   [ ] Changes: ____________

## 2. Approve or reject: gain set v2 (DD-011)
- Read: `reports/SCENARIO_FINDINGS.md` (v1 unstable, v2 stable, controller comparison) and `DESIGN_DECISIONS.md` DD-011
- Decision: [ ] Approve   [ ] Reject   [ ] Re-tune

## 3. Decide: roll-sign convention in `controller_step.m`
- Positive roll = right wing down; a north (+Y) demand needs negative roll. Verified by tests, but it is your call.
- Decision: [ ] Keep   [ ] Change

## 4. Decide: unused angular-damping parameter
- Defined in the config but never applied by the physics. Applying it would change validated results.
- Decision: [ ] Leave unapplied   [ ] Apply   [ ] Remove

## 5. Decide: control-loop schematic panel in the simulator
- Decision: [ ] Add   [ ] Not now

## 6. Background (read if time allows)
- `reports/SIMULATION_READINESS_ASSESSMENT.md`: what the simulation can and cannot claim
- `reports/PILOT_MODE_VALIDATION.md`: 44 pilot-mode checks
- Hands-on: `cd Simulation/MATLAB; addpath(genpath(pwd)); pp_drone_sim`. Please try mouse-drag on the sticks and report frame rate.
