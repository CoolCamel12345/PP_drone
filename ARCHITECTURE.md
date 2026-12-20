# System Architecture — PP Drone

**Document ID:** PPDR-ARCH-001
**Revision:** 0 (concept architecture)
**Status:** Collaborative draft; indoor hover and controls sequence approved; component architecture not frozen
**Parent:** [MISSION.md](MISSION.md)
**Requirements:** [REQUIREMENTS.md](REQUIREMENTS.md)

## 1. Purpose

Describe the system boundary, principal subsystems, interfaces, and current candidate hardware for the first quadcopter. This is an engineering concept baseline, not a build-to drawing, electrical netlist, or flight release.

## 2. Operational concept

A single pilot uses a handheld 2.4 GHz transmitter to command an indoor, low-disturbance quadcopter. Four brushless motors and fixed-pitch propellers provide lift and attitude control. An onboard IMU and flight-control software estimate attitude and command motor outputs. The operator configures and logs the system through a USB-connected computer. A separate balance charger charges the removable battery.

The approved first-flight performance target is a 1 m hover for 30 s with stated altitude, attitude, and position limits in [REQUIREMENTS.md](REQUIREMENTS.md). Initial tests progress from inspection and props-off bench checks to an approved controlled-area flight. No autonomous navigation, GPS position hold, video link, payload, or long-range mission is included in the initial baseline.

## 3. Functional block diagram

    Pilot
      | stick and switch commands; 2.4 GHz ELRS
      v
    Integrated ELRS receiver ---- serial control data (internal interface) ----+
                                                                               v
    IMU: gyro + accelerometer --------------------------------------> Flight controller
                                                                               |
                                          four motor control outputs          |
                                                                               v
                                                        Four integrated ESC channels
                                                          | 3-phase drive per motor
                                                          v
                                                   Four brushless motors
                                                          v
                                                   Four open propellers

    Removable 3S LiPo -- XT30 --> battery pads / power distribution --> FC and ESC
    Configuration computer <-- USB-C via supplied board adapter --> flight controller
    Balance charger <-- 3S balance connector; pack removed from aircraft --> LiPo
    Flight data/logs --> analysis and MATLAB or comparable dynamics model

This is a logical diagram. Board-internal power routing and receiver connections are not discrete external wires. Actual purchased board revision and its documentation govern assembly.

## 4. Subsystems and interfaces

| Subsystem | Function | External interfaces | Candidate / status |
|---|---|---|---|
| Primary structure | Carry components/loads; provide motor geometry, battery retention, serviceable joints | Motor bolt pattern, FC mount, battery restraint, fasteners, landing contact | Printed PLA concept; arm attachment and load validation open |
| Propulsion | Generate lift and control moments | Four 3-phase motor connections; prop hub/mount | iFlight XING2 1404 3000KV x4 and Gemfan 3016-3 candidate; exact match and margin unverified |
| Energy storage | Supply propulsion and avionics | XT30 main connector; 3S balance connector | RDQ standard 11.1 V 3S 650 mAh XT30 candidate; dimensions and mass in [BOM.md](BOM.md) |
| Flight electronics | Sense motion and generate four motor commands | BAT+/BAT−, ESC1–ESC4 phase pads, USB connector/adapter, onboard RX | BETAFPV F4 2–3S 20A AIO FC V1 candidate; exact revision and ratings to confirm |
| Command and control | Convert pilot stick inputs into receiver data | Wireless 2.4 GHz ELRS link | RadioMaster Pocket ELRS FCC + integrated receiver candidate; no separate aircraft RX |
| Configuration and analysis | Configure, log, model, and compare behavior | USB; log export; simulation input/output | Betaflight-compatible setup candidate for baseline; MATLAB or comparable model; custom PID path open |
| Charging | Safely charge removable pack | AC input; keyed 3S balance connector | SkyRC e3S 2S/3S balance charger candidate for standard LiPo; verify exact pack compatibility |
| Test and data | Gather evidence and support iteration | Scale, caliper, multimeter, logging/observer/video, propulsion fixture as available | Equipment availability and calibration records TBD |

## 5. Candidate interfaces and wiring rules

The component-level map is [outputs/quad_rev_a.kicad_sch](outputs/quad_rev_a.kicad_sch). Its graphics label intended interfaces; it is not an ERC-checked netlist or PCB design.

- Battery XT30 positive connects to AIO BAT+; battery negative connects to BAT−/ground. Verify board pads, battery polarity, and actual connector wiring before power is applied.
- The supplied filter capacitor, if present in the purchased board kit, is connected across the battery pads with polarity verified from its markings and board instructions.
- AIO ESC1 through ESC4 drive the three phase wires of M1 through M4. Phase order is not an assumed polarity; verify motor numbering and direction with propellers removed.
- The ELRS receiver is integrated on the candidate board. It has no separate receiver signal/power harness in this architecture.
- Use the board-supplied USB adapter/cable only after confirming the physical connector and orientation for the selected revision.
- The balance charger connects to the battery balance lead as a separate bench operation, with the battery removed from the aircraft. Confirm connector keying and charger cell labels; do not infer pin orientation by wire color alone.

## 6. Mechanical concept envelope (not frozen)

Current OpenSCAD parameters are 128 mm diagonal motor-center spacing, a 58 mm two-plate center, four nominally replaceable arms, 26 mm FC mounting pattern, 9 mm square M2 motor pattern, and approximately 76.5 mm propeller envelopes. The existing battery placeholder is 63 × 30 × 16 mm; the candidate seller lists a 64 × 28 × 20 mm pack, so this interface is not yet fit-checked. Component package dimensions, estimated mass, and open interfaces are tracked in [BOM.md](BOM.md). These are placeholders based on candidate data and must be checked against actual hardware, fastener engagement, prop clearance, wiring paths, print orientation, and structural analysis.

The concept uses exposed propellers and does not yet include developed landing gear. Landing features, crash load paths, arm joint geometry, center-plate stiffness, and vibration isolation remain to be designed. PLA is a prototype material; its use does not establish strength, impact performance, or thermal margin.

## 7. Control and software architecture decision

The approved sequence is established commercial firmware for baseline integration and first flight, followed by custom roll/pitch PID work in MATLAB or Python. A commercial AIO and supported firmware are attractive for low-cost checkout, but this candidate architecture does not prove that custom control software can be deployed, instrumented, or safely integrated. The hardware and interface route for custom control remain unresolved.

Required staged approach:

1. Identify the as-purchased controller target, sensor orientation, firmware, configuration, and receiver link.
2. Establish a props-off commercial-firmware baseline and verify receiver, motor mapping, arming, disarming, and failsafe.
3. Develop the rotational dynamics model and custom roll/pitch PID in MATLAB or Python; tune in simulation and compare against logged flight data.
4. Test offline against recorded sensor data, then select a HIL or appropriately safeguarded restrained path and demonstrate bounded outputs with propellers removed where applicable.
5. Conduct staged verification and independent safety checks, retain a tested commercial-firmware fallback, and require a separate readiness approval before any custom-control flight.

No step implies custom code is flight-ready. See [REQUIREMENTS.md](REQUIREMENTS.md) and [TEST_PLAN.md](TEST_PLAN.md).

## 8. Candidate BOM and rationale

The itemized candidate BOM, order links, pricing snapshot, package dimensions, mass estimate, and interface actions are maintained in [BOM.md](BOM.md). The earlier estimate is $255.88 before shipping/tax, with a provisional current-price subtotal of $263.56 if the displayed iFlight 1404 unit price applies to the 3000KV variant. Both leave limited room for delivery/tax; neither is a checkout-ready or procurement-approved cart.

| Item | Candidate | Research snapshot | Rationale and open issue |
|---|---|---:|---|
| FC / 4-in-1 ESC / receiver | BETAFPV F4 2–3S 20A AIO FC V1 | $54.99 | Combines FC, four ESC channels, and ELRS RX; 2–3S input and compact mount. Verify revision, rating interpretation, connectors, firmware, and receiver version. |
| Motors | iFlight XING2 1404 3000KV x4 | $87.96 | Small brushless class with documented 3S–4S use. Published peak-current/test setup does not validate this exact 3S prop pairing. |
| Propellers | Gemfan 3016-3, two sets | $7.98 | Low-cost 3-inch, 3-blade candidate. Verify 1.5 mm bore retention and compatibility with motor bell before operation. |
| Battery | RDQ 11.1 V 3S 650 mAh XT30 | $15.49 | Standard LiPo selected over a LiHV variant to avoid unverified 13.05 V full-charge compatibility. Verify chemistry, dimensions, mass, and connector revision. |
| Transmitter | RadioMaster Pocket ELRS FCC | $71.50 | Fits onboard ELRS concept; cells separate. Confirm region, RF module, and firmware compatibility. |
| Transmitter cells | Two RadioMaster 18650 cells | $11.99 | Included because no transmitter is owned. Verify radio cell chemistry and charging guidance. |
| Charger | SkyRC e3S | $22.65 | 2S/3S LiPo-compatible balance charger candidate. Confirm exact unit and follow manufacturer instructions. |
| **Subtotal** | **Before shipping/tax** | **$255.88 prior snapshot; $263.56 provisional current-price update** | Leaves $36.44 at provisional price for delivery/tax and omissions; delivered budget not closed. |

Price and design source links and dimensions are listed in [BOM.md](BOM.md). Price/stock snapshot checked 2026-12-20; verify before procurement.

## 9. Architecture risks and closure evidence

| Risk | Consequence | Closure evidence |
|---|---|---|
| Custom PID deployment path unresolved | Mission success criterion may not be achieved with selected AIO/firmware | Controller/firmware trade; supported build/debug path; bench and simulation evidence |
| Motor/prop interface and performance not established | Hub mismatch, insufficient thrust, excessive current/heat, short flight time, or component damage | Confirm physical retention interface, then obtain exact-combination data and/or controlled static thrust/current/temperature test |
| Printed joints and PLA unvalidated | Structural failure or excessive vibration | As-built review, documented load cases, analysis and representative proof/impact/vibration tests |
| Component revision/firmware mismatch | Miswiring, bind failure, incompatible configuration, or damaged board | Revision records, official manuals, props-off setup checks |
| $300 budget at risk | Procurement cannot meet budget | Itemized delivered-cost estimate and approved scope trade |
| No position hold in initial stack | Pilot workload during station-keeping | Defined flight envelope, appropriate site, observer/measurement plan |

## 10. Reference framework

- NASA [Systems Engineering Handbook](https://www.nasa.gov/reference/systems-engineering-handbook/) for architecture, interfaces, traceability, integration, and verification planning.
- ASTM [F2910-22](https://store.astm.org/f2910-22.html) and [F3002-22](https://store.astm.org/f3002-22.html) as engineering references; no compliance claim.
- Betaflight [setup](https://betaflight.com/docs/wiki/getting-started/setup-guide), [safety](https://betaflight.com/docs/wiki/guides/current/Safety), and [failsafe](https://betaflight.com/docs/wiki/guides/current/Failsafe) documentation for candidate firmware; follow the selected version.
- ExpressLRS [binding documentation](https://www.expresslrs.org/1.0/quick-start/binding/) for radio/receiver compatibility; verify installed versions.
