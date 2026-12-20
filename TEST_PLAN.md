# Verification and Test Plan — PP Drone

**Document ID:** PPDR-VTP-001
**Revision:** 0
**Status:** Draft for project-lead approval
**Related:** [REQUIREMENTS.md](REQUIREMENTS.md), [ARCHITECTURE.md](ARCHITECTURE.md), [PLAN.md](PLAN.md)

## 1. Purpose

Define evidence and staged verification for the initial quadcopter. This is a test framework, not authorization to energize motors or fly. Review each procedure against as-built hardware and current manufacturer instructions before execution.

## 2. Verification methods

- **Inspection (I):** visual or dimensional check against a drawing, requirement, or interface record.
- **Analysis (A):** calculation or model with documented inputs, assumptions, and applicable uncertainty.
- **Demonstration (D):** show an observable function under defined conditions.
- **Test (T):** measure response using a defined configuration, procedure, instrumentation, and pass/fail criteria.

Record requirement IDs, item serial/revision, firmware/configuration, procedure revision, operator, date/site/environment, equipment, raw results, status, anomalies, and disposition. Retain raw data separately from processed plots.

## 3. Safety and test controls

1. Follow current manufacturer instructions for the battery, charger, controller, motors, and radio. Confirm exact battery chemistry, cell count, connector, and voltage limits before charging or connecting.
2. Keep propellers removed for assembly, firmware/configuration, USB work, motor mapping/direction, radio setup, and all bench tests unless a reviewed procedure explicitly requires installed propellers.
3. Treat an armed aircraft as capable of immediate motor start. Establish and verify deliberate arming/disarming. Keep people clear of the rotor plane and use a suitable controlled test area.
4. Do not use an improvised restraint for powered propulsion tests. Any static-thrust fixture must be engineered for expected loads, appropriately guarded/located, and reviewed. If suitable equipment is unavailable, defer the test and record the limitation.
5. Before flight, identify pilot, observer if used, site boundary, weather limits, emergency landing area, abort criteria, battery plan, and applicable operating rules. Do not fly if a critical check is incomplete or results are unexplained.
6. After impact or abnormal vibration, disconnect the battery and inspect arms, mounts, fasteners, wiring, battery, and propellers before further operation.

Betaflight’s published safety guidance recommends removing propellers for setup and motor testing. Apply documentation for the actual firmware version and board.

## 4. Test sequence and acceptance framework

| Test ID | Requirement(s) | Activity / evidence | Proposed acceptance / status |
|---|---|---|---|
| V-000 Scope, cost, and schedule review | SYS-007, MECH-008, CST-001, CST-002, SCH-001 | Review scope against mission; audit delivered-cost estimate and actual spend; compare phase status and forecast with 1–3 month target | Non-goals and size/buildability priorities retained; total cost forecast is at or below $300 or a scope trade is approved; schedule variance is recorded |
| V-001 Configuration and document inspection | SYS-007, SYS-008, MECH-007, ELEC-001, ELEC-004 | Record actual component IDs/revisions, firmware, CAD and wiring-map revision; inspect drawing and connector labels | Later-test hardware is identifiable; no critical interface undocumented |
| V-002 Dimensional and assembly inspection | MECH-001–005, MECH-007–009, ELEC-007 | Inspect material/process and measure critical interfaces; inspect printed parts, fasteners, motor/FC fit, battery retention, routing, and prop clearance | Material and print process match approved baseline; no interference, loose/missing hardware, damaged print, or contact through planned envelope; tolerances TBD by design release |
| V-003 Mass and CG | MECH-006, PERF-005 | Weigh flight configuration and determine CG using documented method | Results recorded; within approved mass/CG bounds, TBD before flight release |
| V-004 Power, polarity, and charger compatibility, props off | ELEC-002, ELEC-003, ELEC-005 | Inspect polarity/continuity unpowered; check battery/charger chemistry, cell count, connector and voltage compatibility against current manuals; controlled power-on checks and rail measurements | Correct polarity and compatible charger configuration; no abnormal heating/smoke; rails within component specs; stop on anomaly |
| V-005 Receiver and transmitter | SYS-002, SYS-005, SYS-006, ELEC-006 | Confirm stick/channel mapping, endpoints, switch state, receiver version, link operation, and loss-of-link indication in configurator with props removed | Pilot axes and arm/disarm controls map correctly; versions bind and pass defined ground check; loss-of-link state is observable |
| V-006 Arming, disarming, failsafe | SYS-004, SYS-005 | With props removed, verify arming inhibit/command and motor output stop on disarm; remove command link under controlled props-off conditions | Observed response matches approved configuration and is recorded; bench check alone does not establish airborne behavior |
| V-007 Sensor orientation and motor mapping | SYS-003, ELEC-004 | Verify displayed attitude follows physical rotations; use low-command firmware motor test with props removed | Axis orientation, motor mapping, and spin direction documented |
| V-008 Structural static/fit assessment | MECH-003–005, MECH-009 | Inspect joints; assess design loads; optionally test representative printed part/joint with reviewed fixture | No slip, fracture, permanent deformation, or unacceptable vibration under approved load case; criteria set before test |
| V-009 Propulsion characterization | PERF-005, ELEC-003 | If suitable equipment exists, measure thrust/current/voltage/temperature for actual combo with reviewed fixture | Measured thrust margin and electrical/thermal limits meet approved values; margins TBD; no flight release without credible argument |
| V-010 Model and PID simulation | SW-001, SW-003–005 | Run documented cases for hover equilibrium, bounded attitude commands, disturbances, saturation, and parameter variations; compare with credible measurements | Approved stability/performance metrics pass and are traceable to plots/logs; metrics and uncertainty bounds TBD before execution |
| V-011 Props-off controller bench/HIL | SW-001–003, SW-006 | Run custom-control build on approved target/HIL path; check bounded outputs and failsafe with props removed | No unintended arming/output, numerical instability, unbounded command, or unexplained reset; criteria tailored to selected controller |
| V-012 Flight readiness review | Applicable requirements | Review configuration, records, anomalies, roles, site, weather, rules, battery, prop installation, controls, failsafe, emergency plan | Written go/no-go; critical requirements pass or are dispositioned; project lead authorizes flight |
| V-013 Baseline hover/flight | SYS-001–003, SYS-006, PERF-001–004 | Incremental pilot-controlled flight in approved conditions; log duration, configuration, observations, and available telemetry/video | At least 180 s continuous controlled hover/flight with no uncontrolled oscillation, unintended disarm, or control loss. Hover envelope must be approved first; otherwise characterization only |
| V-014 Custom PID flight demonstration | SW-001–006 | Only after separate control readiness review, conduct controlled incremental flight with documented software/configuration and abort plan | Approved custom-PID metrics pass with reproducible evidence. This draft does not authorize this test |

## 5. Flight-test progression

1. Complete V-001 through V-007 with propellers removed.
2. Close structural and propulsion feasibility evidence or document approved limitations.
3. Conduct readiness review; define initial low-risk flight envelope and acceptance criteria.
4. Install correct propellers only for approved flight; inspect orientation and retention before arming.
5. Begin with the shortest controlled checkout needed to confirm attitude response and command direction. Land and inspect before increasing duration or maneuvering.
6. Extend toward the 180-second target only after an uneventful sortie and acceptable battery/temperature/current observations.
7. Keep custom PID testing separate from commercial-baseline tests unless the control trade explicitly selects and verifies custom code for the first aircraft.

## 6. Abort and stop criteria

Do not start, or immediately end the applicable test, for reversed/unknown control response, unstable oscillation, unexpected motor start, receiver/failsafe uncertainty, abnormal sound/vibration, loose/damaged structure, battery swelling/heat/damage, connector heating, unexpected current/voltage, people entering the controlled area, deteriorating weather, or loss of situational awareness. Disarm when safe, disconnect battery, preserve logs, and record the event before changing configuration.

## 7. Evidence and reporting

For every test, record: test and requirement IDs; procedure revision/date; aircraft configuration, commit, and firmware; battery ID/condition/starting state; site/environment; equipment and accuracy; operator/observer; raw-data paths; expected criteria; observed result; pass/fail/inconclusive; anomalies/corrective actions/retest; reviewer/disposition.

Store raw measurements/logs in data/ and reviewed plots/reports/records in reports/. Never overwrite raw data to make a plot; record the processing script and version.

## 8. References

- NASA [Systems Engineering Handbook](https://www.nasa.gov/reference/systems-engineering-handbook/), verification planning and objective evidence.
- Betaflight [Safety](https://betaflight.com/docs/wiki/guides/current/Safety), [Setup Guide](https://betaflight.com/docs/wiki/getting-started/setup-guide), and [Failsafe](https://betaflight.com/docs/wiki/guides/current/Failsafe). Follow documentation corresponding to as-built firmware.
- FAA [AC 91-57D](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-57D.pdf) and [recreational flyer guidance](https://www.faa.gov/uas/recreational_flyers); applicability depends on actual purpose and conditions.
- ASTM [F2910-22](https://store.astm.org/f2910-22.html) and [F3002-22](https://store.astm.org/f3002-22.html) as engineering references; no compliance claim.
