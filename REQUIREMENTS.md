# System Requirements — PP Drone

**Document ID:** PPDR-REQ-001
**Revision:** 1 (approved performance and controls baseline; other items remain open)
**Status:** Project-lead approved for initial hover and controls objectives, 2026-12-20; design baseline remains open
**Parent:** [MISSION.md](MISSION.md)

## 1. Purpose and scope

This document translates the project mission into verifiable system-level requirements for the first quadcopter and its supporting development activities. It covers the aircraft, remote-control link, essential ground equipment, flight-control learning objective, simulation, and evidence needed to evaluate the prototype.

The project is an educational prototype, not a production aircraft or an airworthiness approval program. “Shall” statements are proposed requirements; values marked **TBD** or **provisional** require project-lead approval before design freeze. Compliance with a standard is not claimed unless a requirement explicitly says so and objective evidence is produced.

## 2. Baseline and conventions

The current concept is a manually piloted, four-motor quadcopter with open propellers, commercially available electronics, and primarily 3D-printed PLA structure. Initial test conditions are indoors with low disturbance and no strong wind. Current CAD and component choices are concepts, not released designs.

Verification methods: **I** inspection, **A** analysis, **D** demonstration, **T** test. Requirements shall be traceable to evidence in [TEST_PLAN.md](TEST_PLAN.md).

## 3. System requirements

| ID | Requirement | Verification | Basis / status |
|---|---|---|---|
| SYS-001 | The system shall use a four-motor, four-propeller multirotor configuration capable of pilot-controlled vertical takeoff, hover, translation, and landing. | I, D | Mission; proposed baseline |
| SYS-002 | The pilot shall be able to command roll, pitch, yaw, and collective thrust through a wireless transmitter. | D, T | Mission |
| SYS-003 | The aircraft shall provide IMU-based feedback for attitude stabilization. | I, D | Mission; sensor and firmware configuration TBD |
| SYS-004 | The aircraft shall provide a deliberate pilot arming command and a disarm command that stops motor drive. | D, T | Mission; implementation to be verified |
| SYS-005 | Loss or invalidity of the command link shall produce a configured, documented failsafe response. The response shall be evaluated for the baseline aircraft and operating area before flight. | I, D, T | Safety-derived |
| SYS-006 | The initial aircraft shall be controllable by one pilot while remaining within visual line of sight. | D | Mission / operating concept |
| SYS-007 | The initial system shall not require autonomous navigation, waypoint following, obstacle avoidance, or beyond-visual-line-of-sight operation. | I, D | Mission non-goals |
| SYS-008 | The system shall retain configuration, test, and design records sufficient to reproduce the prototype configuration and identify changes between tests. | I | Mission; systems-engineering practice |

## 4. Performance requirements

| ID | Requirement | Verification | Basis / status |
|---|---|---|---|
| PERF-001 | The baseline aircraft shall maintain controlled hover at a target altitude of **1.0 m for at least 30 seconds** on one battery in an indoor, low-disturbance environment without strong winds. | T | Project-lead approved, 2026-12-20 |
| PERF-002 | During PERF-001, altitude shall remain within **±0.25 m** of target, roll and pitch within **±5°** of level, and position drift within a **1 m radius** of the hover start point. | T | Initial acceptance criteria approved by project lead, 2026-12-20; measurement method to be selected |
| PERF-003 | Following a defined small disturbance, roll and pitch shall return to within **±2°** of level within **2 seconds**, with no sustained oscillation or loss of control. | T | Initial acceptance criteria approved by project lead, 2026-12-20; disturbance magnitude and method remain TBD |
| PERF-004 | The aircraft shall demonstrate commanded roll, pitch, yaw, climb, descent, and lateral/longitudinal translation in a controlled flight test. | D, T | Mission |
| PERF-005 | Performance shall be characterized using recorded observations and, where supported, flight telemetry. At minimum, record configuration, battery condition, test conditions, and flight duration. | I, T | Mission; logging capability TBD |
| PERF-006 | Motor/propeller selection shall provide adequate thrust, current, and thermal margin for approved takeoff mass and battery voltage. Numerical margins are TBD until mass and propulsion data are available. | A, T | Safety and feasibility; candidate pairing unverified |

**Measurement note:** The current candidate has no GPS position hold. Select an indoor altitude/position measurement method and quantify the PERF-003 disturbance before execution; user approval of the target values does not establish a measurement method. Do not claim the criteria have been demonstrated until objective evidence exists.

## 5. Physical and mechanical requirements

| ID | Requirement | Verification | Basis / status |
|---|---|---|---|
| MECH-001 | The initial structural prototype shall be predominantly manufactured on the project Prusa printer using PLA, except where commercial hardware or another material is required at a safe interface. | I | Mission / available process |
| MECH-002 | The airframe shall use a modular layout in which damaged structural parts can be replaced without replacing the complete airframe. | I, D | Mission concept; replaceable arms proposed |
| MECH-003 | The design shall provide defined mounting and retention interfaces for the flight controller, battery, motors, and wiring. | I | Mission; dimensions TBD from actual hardware |
| MECH-004 | The design shall maintain propeller, frame, wiring, and ground clearances through the intended motor/propeller operating envelope. | A, I, T | Safety-derived |
| MECH-005 | Printed motor mounts and arm joints shall be assessed for static strength, joint slip, impact damage, and vibration transmission before flight release. | A, I, T | Mission mechanical open questions; load cases TBD |
| MECH-006 | The center of gravity shall be measured and documented with the flight battery installed. The approved CG range is TBD from selected geometry and controller requirements. | I, A | Design input required |
| MECH-007 | The CAD release shall identify units, material/process assumptions, critical dimensions, fasteners, and revision. | I | Configuration control |
| MECH-008 | The initial concept shall prioritize buildability and repairability over minimum dimensions. | I, review | User direction; no maximum envelope set |
| MECH-009 | Open propellers are retained for the initial concept. Flight-test area and procedures shall account for exposed rotating propellers. | I, review | User direction; see TEST_PLAN.md |

## 6. Electrical and power requirements

| ID | Requirement | Verification | Basis / status |
|---|---|---|---|
| ELEC-001 | The aircraft shall use commercially available, documented primary electronics and propulsion components for the initial prototype. | I | Mission |
| ELEC-002 | Battery voltage, connector polarity, charge compatibility, and component voltage limits shall be checked against actual purchased revisions before connection. | I, A, T | Safety-derived |
| ELEC-003 | Power distribution shall supply the flight controller, receiver, and four motor drive channels within documented voltage and current limits. | A, T | Mission; current/thrust margin TBD |
| ELEC-004 | Electrical interface documentation shall identify each used external power, motor, receiver, USB, and charging interface, including polarity or pin order where applicable. | I | Mission / wiring-map deliverable |
| ELEC-005 | Battery charging shall use a charger compatible with exact chemistry, cell count, balance connector, and voltage limits. Charging shall follow battery and charger manufacturer instructions. | I, D | Safety-derived |
| ELEC-006 | No external receiver harness shall be assumed where the selected controller has an integrated receiver; actual board revision and firmware compatibility shall be confirmed. | I, D | Candidate AIO architecture |
| ELEC-007 | The battery shall be retained against expected flight and landing loads without loading or abrading conductors. | I, T | Mechanical/electrical interface |

## 7. Software and controls requirements

| ID | Requirement | Verification | Basis / status |
|---|---|---|---|
| SW-001 | The project shall develop and document custom roll/pitch PID controllers in MATLAB or Python, model rotational dynamics, tune gains in simulation, and compare simulated response with logged flight data. | I, A, T | Project-lead approved development sequence, 2026-12-20 |
| SW-002 | First flight shall use established commercial flight-controller firmware. Custom control shall progress through offline recorded-sensor-data testing, then HIL or appropriately safeguarded restrained testing; flight use requires staged verification, independent safety checks, separate project-lead readiness approval, and a tested commercial-firmware fallback. | I, A, T, review | Project-lead approved sequence; does not authorize custom-control flight |
| SW-003 | Software architecture shall separate sensor acquisition, attitude estimation, control law, motor mixing/output, configuration, and logging sufficiently to support analysis and iteration. | I, A | Mission modularity and learning |
| SW-004 | The model shall represent motor response, thrust, and rigid-body rotational dynamics at a level appropriate to available data. Assumptions and parameter sources shall be recorded. | I, A, T | Mission simulation objective |
| SW-005 | Simulation outputs shall be compared with experimental measurements; significant discrepancies shall be documented and used to update the model or explain its limits. | A, T | Mission |
| SW-006 | Code shall not be treated as flight-ready solely because it compiles or passes simulation; implementation-specific hardware-in-the-loop and flight-release criteria require approval. | Review | Safety-derived |

## 8. Cost and schedule constraints

| ID | Requirement | Verification | Basis / status |
|---|---|---|---|
| CST-001 | Total first-prototype project spend shall target no more than **$300**, including required aircraft electronics, transmitter, battery, charger, shipping, and tax. | I, A | Mission and user target; prior candidate BOM estimate $255.88 and provisional updated subtotal $263.56 are both before shipping/tax and remain at risk |
| CST-002 | Cost tracking shall distinguish quoted/observed price, shipping/tax, purchased cost, and excluded items. | I | Budget control |
| SCH-001 | Initial development shall target completion within **1–3 months**, subject to parts availability, review decisions, and test access. | I | Mission; planning target |

The prior candidate BOM estimate is **$255.88 before shipping and tax**, including a $15 fastener/strap allowance and one spare prop set. A provisional update using the current displayed iFlight motor unit price is **$263.56**, before shipping/tax and pending confirmation of the exact 3000KV variant. The estimate excludes tools, optional test equipment, replacement parts beyond that prop set, and shipping/tax. CST-001 is not yet demonstrated.

## 9. Regulatory and standards context

Before flight, identify and follow rules applicable to actual flight purpose, location, aircraft mass, and operating category. In the United States, 49 U.S.C. § 44809 and FAA AC 91-57D address limited recreational operations and related educational/research contexts; [14 CFR Part 107](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107) applies to operations within its scope. This document is not legal advice and does not establish an exemption or authorization.

ASTM F2910-22 (small UAS design, construction, and test) and ASTM F3002-22 (small UAS command-and-control systems) are useful engineering references. Their scopes and intended uses extend beyond this student prototype; this project does **not** claim conformance or certification. Full standards text is required before any clause-level compliance claim. NASA’s Systems Engineering Handbook is used as process guidance for traceability and verification, not as an airworthiness standard.

## 10. Open items

1. Select instrumentation for indoor altitude and position measurement and define the “small disturbance” for PERF-003.
2. Confirm exact component revisions and close motor/prop interface and thrust/current/thermal margin.
3. Establish measured takeoff mass, CG range, frame load cases, and structural acceptance evidence.
4. Confirm complete delivered budget including tax, shipping, and any missing setup/consumable items.
5. Define the indoor site, controlled test boundary, and applicable operating rules before flight.

## 11. References

- [MISSION.md](MISSION.md), project mission and objectives.
- NASA, [Systems Engineering Handbook](https://www.nasa.gov/reference/systems-engineering-handbook/).
- Candidate parts and dimension records: [BOM.md](BOM.md).
- ASTM F2910-22, [Standard Specification for Design and Construction of a Small Unmanned Aircraft System](https://store.astm.org/f2910-22.html).
- ASTM F3002-22, [Standard Specification for Design of the Command and Control System for Small Unmanned Aircraft Systems](https://store.astm.org/f3002-22.html).
- [49 U.S.C. § 44809](https://uscode.house.gov/uscode/text/49/44809), exception for limited recreational operations.
- FAA, [AC 91-57D](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-57D.pdf) and [Recreational Flyers guidance](https://www.faa.gov/uas/recreational_flyers).
- [14 CFR Part 107](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107), Small Unmanned Aircraft Systems.
