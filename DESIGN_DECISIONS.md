# Design Decision Record — PP Drone

**Document ID:** PPDR-DD-001
**Revision:** 0
**Status:** Collaborative draft; entries marked Proposed are not approvals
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
- **Consequences:** Confirm exact board revision, ESC rating interpretation, electrical limits, prop/motor mounting fit, thrust/current margin, and receiver/transmitter firmware before procurement. Current subtotal is about $270.36 before shipping/tax and does not close the total-project budget.

### DD-007 — Flight-control learning sequence

- **Status:** Open decision requiring owner approval
- **Decision under evaluation:** Use supported commercial firmware for initial aircraft checkout while developing the mission-required custom PID first in simulation and then through props-off bench/HIL testing. Authorize flight use only after a separate readiness review.
- **Rationale:** The mission requires custom PID development, while first flight should remain simple and supported. Separating baseline integration from controller research avoids treating unvalidated code as flight-ready.
- **Alternatives:** Custom PID on first flight; commercial firmware only; select a controller platform designed for custom firmware/HIL.
- **Consequences:** Compatibility of the current AIO/firmware with custom control is unproven. Resolve source/build access, sensor and motor-output interfaces, debug capability, and rollback path.

### DD-008 — First flight-duration target

- **Status:** Provisional user target; convert to approved requirement
- **Decision:** Target at least 3 minutes of continuous controlled hover/flight on one battery.
- **Rationale:** This is the user’s selected initial flight-duration target.
- **Consequences:** Define battery state, flight mode, pilot inputs, environment, and measurement method. Feasibility depends on verified mass and propulsion data.

### DD-009 — Budget ceiling

- **Status:** Mission constraint; feasibility at risk
- **Decision:** Target total project spend of $300.
- **Rationale:** Mission and user-defined budget.
- **Consequences:** Current $270.36 parts subtotal excludes tax, shipping, spares, tools, consumables, and test equipment. Update delivered-cost estimates before procurement.

### DD-010 — Initial operating scope

- **Status:** Proposed baseline
- **Decision:** Start with manual visual-line-of-sight outdoor tests; no autonomous navigation, camera, GPS hold, or long-range capability in the initial baseline.
- **Rationale:** Matches the initial learning scope and keeps interfaces limited.
- **Consequences:** Select an appropriate legal and controlled test location; account for wind and lack of autonomous station-keeping. Applicable U.S. operating category depends on actual purpose and location.

## 3. Open decisions

1. Define arm joint, fastener count, repair time target, and field-serviceability.
2. Select the flight stack and custom PID deployment path.
3. Confirm propulsion class and exact matched motor/prop/battery combination.
4. Define mass, CG, durability/load factors, and structural acceptance criteria.
5. Decide battery retention and future landing-gear interface.
6. Establish budget treatment for tax, shipping, spares, tools, and test equipment.
7. Define hover measurement envelope and flight-test site constraints.
