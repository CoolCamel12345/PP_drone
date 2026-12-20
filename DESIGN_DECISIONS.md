# Design Decision Record — PP Drone

**Document ID:** PPDR-DD-001
**Revision:** 1
**Status:** Collaborative draft; project-lead approvals are identified per entry
**Decision owner:** Project lead (Warren Schindler)
**Related:** [MISSION.md](MISSION.md), [REQUIREMENTS.md](REQUIREMENTS.md), [ARCHITECTURE.md](ARCHITECTURE.md)

## 1. Decision method

This log records consequential choices, alternatives, rationale, assumptions, and closure evidence. A decision is **Proposed** until approved by the project lead. New evidence may reopen an approved decision; changes shall be recorded rather than silently replacing the rationale.

## 2. Decision register

### DD-001 — First aircraft configuration

- **Status:** Proposed baseline
- **Decision:** Start with a conventional four-motor quadrotor; defer tiltrotor/eVTOL conversion to a future platform.
- **Rationale:** A quad provides a tractable first exercise in structure, propulsion, power, remote control, stabilization, and test workflow. A tilt mechanism introduces additional actuators, linkages, transition control, and failure cases before basic multirotor behavior is characterized.
- **Alternatives:** Tiltrotor as first build; fixed-wing VTOL; ducted quad.
- **Consequences:** The first prototype will not demonstrate horizontal transition or VTOL cruise efficiency. Future eVTOL work can reuse workflow and data, but not assume this airframe scales directly.

### DD-002 — Open propellers and first-flight simplicity

- **Status:** User-selected concept direction; safety/test implementation remains open
- **Decision:** Use open propellers and prioritize a simple manually piloted first flight.
- **Rationale:** Matches the learning objective and reduces duct mass and geometry complexity.
- **Consequences:** The design has exposed rotating hazards. Test-area selection, propeller installation discipline, pilot/observer roles, and abort criteria are required.

### DD-003 — Initial propeller size class

- **Status:** Proposed; retain flexibility
- **Decision:** Use a 3-inch-class propulsion set as the initial cost-conscious target, but allow a larger class if it materially improves buildability or operating margin within budget.
- **Rationale:** Budget is important; the user is open to a larger design where it improves practicality. No strict dimension has been set. Compactness is a lower priority than ease of construction and robust learning.
- **Consequences:** Freeze only after comparing delivered cost, thrust/current data, physical fit, mass, and printed-arm feasibility. The current 1404/3-inch candidate pairing is not validated.

### DD-004 — Printed structure material

- **Status:** Proposed baseline
- **Decision:** Use PLA for the first structural prototype, printed on the available Prusa printer.
- **Rationale:** Material is available at no purchase cost and supports rapid iteration.
- **Consequences:** PLA does not imply adequate strength or vibration resistance. Print orientation, layer adhesion, heat exposure, motor loads, joint preload, impact damage, and fatigue require evaluation. Later materials may be selected from evidence.

### DD-005 — Modular, mechanically expressive airframe

- **Status:** Proposed baseline; arm-joint design open
- **Decision:** Use a visible modular structure with replaceable structural elements; replaceable arms are the leading concept.
- **Rationale:** The user selected mechanical expressiveness and repairability for the first prototype, leaving visual elegance and specialized landing gear for later work.
- **Alternatives:** Monolithic plate/frame; permanently bonded arms; enclosed center body.
- **Consequences:** Joints add fasteners, mass, local stress concentrations, and possible clamp slip. Load paths and repair method require design and verification. Replacement time/tools are unspecified.

### DD-006 — Commercial electronics baseline

- **Status:** Candidate only; hardware not purchased/verified
- **Decision:** Investigate an integrated flight-controller/ESC/ELRS AIO with commercial motors, transmitter, battery, and charger.
- **Rationale:** Integrated electronics reduce wiring volume and help keep the parts estimate within the $300 target. The user has no transmitter and asked that one be included.
- **Candidates:** BETAFPV F4 2–3S 20A AIO FC V1; iFlight XING2 1404 3000KV motors; Gemfan 3016-3 props; RDQ 3S 650mAh XT30 pack; RadioMaster Pocket ELRS FCC with two 18650 cells; SkyRC e3S charger.
- **Consequences:** Confirm exact board revision, ESC rating interpretation, electrical limits, prop/motor mounting fit, thrust/current margin, and receiver/transmitter firmware before procurement. The current candidate BOM is $255.88 before shipping/tax including a $15 hardware allowance; total delivered cost remains open. See [BOM.md](BOM.md).

### DD-007 — Flight-control learning sequence

- **Status:** Project-lead approved, 2026-12-20
- **Decision:** Use established commercial firmware for baseline integration and first flight. Develop custom roll/pitch PID in MATLAB or Python, model rotational dynamics, tune in simulation, and compare against logged flight data. Integrate only after offline replay of recorded sensor data and a controlled HIL or appropriately safeguarded restrained-testing stage. Enable custom control in flight only after staged verification and independent safety checks; retain a tested commercial-firmware fallback.
- **Rationale:** The mission requires custom PID development, while first flight should remain simple and supported. Separating baseline integration from controller research avoids treating unvalidated code as flight-ready.
- **Alternatives:** Custom PID on first flight; commercial firmware only; select a controller platform designed for custom firmware/HIL.
- **Consequences:** Compatibility of the current AIO/firmware with custom control is unproven. Resolve source/build access, sensor and motor-output interfaces, debug capability, and rollback path before selecting integration hardware. This approval defines the development sequence; it is not flight authorization for custom control.

### DD-008 — Initial indoor hover target

- **Status:** Project-lead approved, 2026-12-20
- **Decision:** Demonstrate a stable hover at 1 m for at least 30 seconds indoors under low-disturbance conditions without strong winds. Initial limits: altitude ±0.25 m; roll/pitch ±5°; drift within a 1 m radius; after a defined small disturbance, return to within ±2° of level within 2 seconds; no sustained oscillation or loss of control.
- **Rationale:** User selected a short, measurable first hover as the first-flight performance objective.
- **Consequences:** Define instrumentation and disturbance magnitude/method before test. No GPS position hold is assumed. The target is approved, but not demonstrated.

### DD-009 — Budget ceiling

- **Status:** Mission constraint; feasibility at risk
- **Decision:** Target total project spend of $300.
- **Rationale:** Mission and user-defined budget.
- **Consequences:** Candidate BOM is $255.88 before tax/shipping including a $15 fastener/strap allowance; total delivered cost remains open. Update estimate before procurement.

### DD-010 — Initial operating scope

- **Status:** Proposed baseline; initial acceptance test environment approved as indoor and low-disturbance
- **Decision:** Begin with manual pilot control in an indoor, controlled, low-disturbance environment for the approved hover demonstration; no autonomous navigation, camera, GPS hold, or long-range capability in the initial baseline.
- **Rationale:** Matches the initial learning scope and keeps interfaces limited.
- **Consequences:** Select an appropriate legal and controlled test location; account for wind and lack of autonomous station-keeping. Applicable U.S. operating category depends on actual purpose and location.

### DD-011 — Simulation controller gain set v2 (2026-12-20)

- **Status:** Accepted by project lead 2026-12-20 for simulation use (not a requirement; not flight-relevant)
- **Decision:** Replace the v1 cascaded-PID gains in `Simulation/MATLAB/+ppdr/default_config.m` with set v2 (roll/pitch rate kp 0.004; yaw rate kp 0.04, ki 0.02; altitude kp 0.25, ki 0.04, kd 0.20, D filter 0.02 s; attitude and position gains unchanged).
- **Rationale:** Linearising the implemented loop showed v1 unstable in the lateral position loop (+0.054 1/s) and yaw loop (+0.035 1/s), with ~3 % altitude gain margin. v2 is stable for the assumed plant, including motor lag x3 and inertia x0.7/x1.3. Evidence: [reports/SCENARIO_FINDINGS.md](reports/SCENARIO_FINDINGS.md).
- **Alternatives considered:** "gentle" and "aggressive" sets (same report). Aggressive is faster but unstable at motor lag x3.
- **Assumptions/open:** Plant (mass, inertia, 40 ms lag, kQ) and propulsion (1606/4S table) are not the candidate aircraft; gains must be re-derived once matched propulsion data exist. The unused `angular_damping` parameter was left unapplied pending a lead decision.

### DD-012 — Interactive simulator architecture (2026-12-20)

- **Status:** Proposed (simulation tooling only)
- **Decision:** One shared physics/controller step (`ppdr.sim_step`) serves Scenario mode (`run_demo`, bit-identical to the prior results) and Pilot mode (`pp_drone_sim`). RC sticks map to controller references (angle / velocity+hold; altitude-hold climb rate or manual collective) in `ppdr.pilot_mapping`; the cascaded PIDs are never bypassed. Sensors are ideal by default; an optional placeholder noise/bias/delay model is clearly labelled and every telemetry value is shown as TRUE or MEAS. Native MATLAB `uifigure` GUI, dark mission-control styling.
- **Alternatives considered:** a Simulink 6-DOF model with a Dashboard (not built: no 6-DOF Simulink model exists; would duplicate the validated MATLAB physics); a separate pilot-only simulator (rejected: duplicate models).
- **Consequences / open:** sensor values are placeholders; the velocity-command loop is P-only (steady droop kv/(kv+c/m)); the interface was exercised headless, not interactively on a desktop. Related fix: position loop now rotates its acceleration demand into the heading frame (it was unstable at large yaw).

### DD-013 — Simulink flight-controller architecture (2026-12-20)

- **Status:** Approved by project lead 2026-12-20 (simulation only; Phase 1 skeleton, no control logic yet)
- **Decision:** Build the flight controller in Simulink from standard blocks as eight interconnected subsystems (Command Processing, Flight Mode Management, State Estimation, Attitude, Angular Rate, Altitude, Motor Mixer, Safety/Failsafe) with bus interfaces (PilotCmd, SensorBus, StateEst, MotorCmd, FCDiag). The existing MATLAB controller is the reference; equivalence is tested before further stages. Physics is not duplicated: `ppdr.plant_step` (extracted from `sim_step`, bit-identical) is called by both MATLAB and Simulink.
- **Alternatives considered:** MATLAB Function blocks wrapping `controller_step` (rejected: hides the controller, no inspectable loops); a Simulink re-implementation of the physics (rejected: duplicate model).
- **Consequences / open:** Evidence and plan in [reports/FLIGHT_CONTROLLER_ARCHITECTURE.md](reports/FLIGHT_CONTROLLER_ARCHITECTURE.md). Altitude, flight modes and estimator are later stages.

### DD-014 — Aerodynamic angular damping not modelled; roll-sign convention kept (2026-12-20)

- **Status:** Decided by project lead (delegated to Claude on the basis of the simplicity goal) for the simulation
- **Decision:** Do not model aerodynamic angular damping; remove the unused `angular_damping_Nm_per_radps` config parameter (it was never read by `rigid_body_rhs`, so no result changes). Keep the existing roll-sign convention in `controller_step.m` (positive roll = right wing down; north demand needs negative roll).
- **Rationale:** The values were unmeasured assumptions (2e-4 to 3e-4 N·m·s/rad). Ignoring damping is simple and conservative: real damping would only add stability margin. Re-add only if bench or flight-derived data justify it.
- **Verification:** unit tests 24/24, all seven scenarios bit-identical to the prior code, pilot validation 44/44 after removal.

### DD-015 — Mechanical concept direction (2026-12-20)

- **Status:** Proposed (needs project-lead approval). Conceptual geometry only.
- **Decision (proposed):** Develop Concept B (Modular Industrial: two-plate chassis, replaceable arms and motor cassettes, top service hatch) as the next baseline, borrowing visual cues from Concept A and weight discipline from Concept C. Concept D's prop guards are a possible later variant.
- **Rationale:** highest unweighted judgement score (B 35, C 31, A 29, D 24 of 45), all flat printable parts, easy FC access, crash-repairable. See [Mechanical/comparison/ENGINEERING_COMPARISON.md](Mechanical/comparison/ENGINEERING_COMPARISON.md).
- **Open / not validated:** no structural, aerodynamic or thermal analysis; Blender and FreeCAD models differ in layout details; hardware dimensions are placeholders; B hatch has 3.75 mm plan clearance to the prop disc in the FreeCAD model; B is the tallest concept (CG unassessed).

## 3. Open decisions

1. Define arm joint, fastener count, repair time target, and serviceability.
2. Confirm propulsion class and exact matched motor/prop/battery combination, including physical prop retention and current margin.
3. Define mass, CG, durability/load factors, and structural acceptance criteria.
4. Decide battery retention and future landing-gear interface.
5. Close total delivered budget and identify any missing setup equipment.
6. Select indoor hover instrumentation and quantify the small-disturbance test method.
