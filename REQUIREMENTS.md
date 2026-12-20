# System Requirements — PP Drone

**Document ID:** PPDR-REQ-001
**Revision:** 0 (initial baseline proposal)
**Status:** Draft for project-lead approval
**Parent:** [MISSION.md](MISSION.md)

## 1. Purpose and scope

This document translates the project mission into verifiable system-level requirements for the first quadcopter and its supporting development activities. It covers the aircraft, remote-control link, essential ground equipment, flight-control learning objective, simulation, and evidence needed to evaluate the prototype.

The project is an educational prototype, not a production aircraft or an airworthiness approval program. “Shall” statements are proposed requirements; values marked **TBD** or **provisional** require project-lead approval before design freeze. Compliance with a standard is not claimed unless a requirement explicitly says so and objective evidence is produced.

## 2. Baseline and conventions

The current concept is a manually piloted, four-motor quadcopter with open propellers, commercially available electronics, and primarily 3D-printed PLA structure. Initial operation is intended to be visual line of sight in an appropriate outdoor area. Current CAD and component choices are concepts, not released designs.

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
| PERF-001 | The baseline aircraft shall achieve a continuous controlled hover/flight interval of at least **180 seconds** on one battery under approved test conditions. | T | User-selected target; provisional until conditions and hover definition are approved |
| PERF-002 | The aircraft shall demonstrate stable, pilot-controlled hover without uncontrolled oscillation, unintended disarm, or loss of control during PERF-001. | T, D | Mission; quantitative attitude/position bounds TBD |
| PERF-003 | The aircraft shall demonstrate commanded roll, pitch, yaw, climb, descent, and lateral/longitudinal translation in a controlled flight test. | D, T | Mission |
| PERF-004 | Performance shall be characterized using recorded observations and, where supported, flight telemetry. At minimum, record configuration, battery condition, test conditions, and flight duration. | I, T | Mission; logging capability TBD |
| PERF-005 | Motor/propeller selection shall provide adequate thrust, current, and thermal margin for approved takeoff mass and battery voltage. Numerical margins are TBD until mass and propulsion data are available. | A, T | Safety and feasibility; candidate pairing unverified |

**Hover definition to approve:** The mission specifies stable hover but no altitude or position tolerance. Before verification, define a measurable envelope consistent with the selected pilot mode and instrumentation. Do not imply GPS position hold; the current candidate has no GPS.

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
| SW-001 | The project shall develop and document a custom PID-based attitude-stabilization implementation. | I, A, T | Mission success criterion |
| SW-002 | Before custom control code is used for flight, it shall be verified in simulation and through a staged bench process with propellers removed; flight use requires an approved readiness review. | I, A, T, review | Safety-derived development gate |
| SW-003 | Software architecture shall separate sensor acquisition, attitude estimation, control law, motor mixing/output, configuration, and logging sufficiently to support analysis and iteration. | I, A | Mission modularity and learning |
| SW-004 | The model shall represent motor response, thrust, and rigid-body rotational dynamics at a level appropriate to available data. Assumptions and parameter sources shall be recorded. | I, A, T | Mission simulation objective |
| SW-005 | Simulation outputs shall be compared with experimental measurements; significant discrepancies shall be documented and used to update the model or explain its limits. | A, T | Mission |
| SW-006 | Code shall not be treated as flight-ready solely because it compiles or passes simulation; implementation-specific hardware-in-the-loop and flight-release criteria require approval. | Review | Safety-derived |

## 8. Cost and schedule constraints

| ID | Requirement | Verification | Basis / status |
|---|---|---|---|
| CST-001 | Total first-prototype project spend shall target no more than **$300**, including required aircraft electronics, transmitter, battery, charger, shipping, and tax. | I, A | Mission and user target; at risk |
| CST-002 | Cost tracking shall distinguish quoted/observed price, shipping/tax, purchased cost, and excluded items. | I | Budget control |
| SCH-001 | Initial development shall target completion within **1–3 months**, subject to parts availability, review decisions, and test access. | I | Mission; planning target |

The current researched parts subtotal is approximately **$270.36 before shipping and tax** and excludes tools, replacement parts, consumables, and test equipment. CST-001 is not yet demonstrated.

## 9. Regulatory and standards context

Before flight, identify and follow rules applicable to actual flight purpose, location, aircraft mass, and operating category. In the United States, 49 U.S.C. § 44809 and FAA AC 91-57D address limited recreational operations and related educational/research contexts; [14 CFR Part 107](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107) applies to operations within its scope. This document is not legal advice and does not establish an exemption or authorization.

ASTM F2910-22 (small UAS design, construction, and test) and ASTM F3002-22 (small UAS command-and-control systems) are useful engineering references. Their scopes and intended uses extend beyond this student prototype; this project does **not** claim conformance or certification. Full standards text is required before any clause-level compliance claim. NASA’s Systems Engineering Handbook is used as process guidance for traceability and verification, not as an airworthiness standard.

## 10. Open items

1. Approve the 180-second target and define test conditions.
2. Define objective hover stability limits and available instrumentation.
3. Decide whether first flight uses commercial firmware and define a safe custom-PID integration path.
4. Confirm component revisions, motor/prop fit, thrust/current/thermal margin.
5. Establish approved takeoff mass, CG range, frame load cases, and structural factors.
6. Confirm complete budget including tax, shipping, tools/consumables, spares, and test equipment.
7. Define operating site, purpose, and applicable operating rules.

## 11. References

- [MISSION.md](MISSION.md), project mission and objectives.
- NASA, [Systems Engineering Handbook](https://www.nasa.gov/reference/systems-engineering-handbook/).
- ASTM F2910-22, [Standard Specification for Design and Construction of a Small Unmanned Aircraft System](https://store.astm.org/f2910-22.html).
- ASTM F3002-22, [Standard Specification for Design of the Command and Control System for Small Unmanned Aircraft Systems](https://store.astm.org/f3002-22.html).
- [49 U.S.C. § 44809](https://uscode.house.gov/uscode/text/49/44809), exception for limited recreational operations.
- FAA, [AC 91-57D](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-57D.pdf) and [Recreational Flyers guidance](https://www.faa.gov/uas/recreational_flyers).
- [14 CFR Part 107](https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107), Small Unmanned Aircraft Systems.
