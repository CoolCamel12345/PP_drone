# PP Drone — Project Status

**As of:** 2026-12-20
**Project lead:** Warren Schindler
**Repository branch:** `codex/airframe-design`
**Status owner:** Codex maintains this snapshot from repository evidence; it does not replace project-lead approvals.

## Executive Summary

PP Drone is an educational first-quadcopter project supporting a longer-term eVTOL learning goal. The current aircraft concept is a compact, open-prop, manually piloted quadcopter with off-the-shelf electronics and a Prusa-printed PLA structure. The project remains in concept and requirements work; no aircraft has been assembled or flown. On 2026-12-20 the project lead approved the initial hover objective (1 m for 30 s indoors, with attitude/position limits) and a staged commercial-firmware-to-custom-PID development sequence. The architecture and hardware remain candidates.

## Completed Work

- Mission and core engineering documents are present: `MISSION.md`, `REQUIREMENTS.md`, `ARCHITECTURE.md`, `DESIGN_DECISIONS.md`, `PLAN.md`, `TEST_PLAN.md`, `AGENTS.md`, and `DEVELOPMENT_WORKFLOW.md`.
- Requirements now record the approved 30 s indoor hover criteria and the approved staged controls plan. The measurement method and disturbance magnitude still need definition; no criteria have been demonstrated.
- Preliminary concept files exist in `outputs/`: editable OpenSCAD packaging CAD, a graphical KiCad wiring/interface map, and a minimal KiCad project. The wiring file is not an ERC-checked netlist or PCB release. Geometry is not manufacturing- or flight-qualified.
- `BOM.md` records an itemized candidate set, current price links, published dimensions, and a first-pass mass estimate. Candidate subtotal is $255.88 before shipping/tax, including $15 for hardware; no parts are recorded as purchased.
- Independent research confirmed the BETAFPV F4 2–3S 20A AIO candidate is listed at $54.99 with 26 mm mounting pitch and an integrated 2.4 GHz ELRS receiver. Exact board outline was not found in published candidate details.
- Research identified a critical packaging mismatch: the current CAD battery placeholder is 63 × 30 × 16 mm, while the candidate RDQ pack is listed as 64 × 28 × 20 mm. The proposed motor and 1.5 mm bore prop attachment also needs a physical retention compatibility check.
- Research assignments in this session have completed. No project files were edited by subagents; Codex integrated their source findings.

## Active Tasks

No tasks are currently in progress. The following are next priorities, not active assignments.

| Task | Assigned agent | Status | Dependencies | Expected deliverable |
|---|---|---|---|---|
| Select indoor altitude/position measurement approach and quantify disturbance test | None | Not started | Available instrumentation and controlled test location | Measurable V-013/V-013A procedure and uncertainty record |
| Confirm exact propulsion electrical and mechanical interfaces | None | Not started | Candidate hardware choice; manuals or samples | Prop retention disposition and credible thrust/current/thermal evidence |
| Reconcile CAD packages and printed mass estimate | None | Not started | Actual/verified FC, motor, battery dimensions; slicer profile | Updated package drawing/model inputs and slicer mass report |
| Close delivered-cost estimate | None | Not started | Shipping destination, tax, exact parts and vendors | Checkout-level BOM forecast under $300 or a scope trade |

## Agent Overview

- **Active agents:** None.
- **Completed this session:** three independent sourcing tasks covering the flight controller, propulsion, and radio/battery/charger. Findings were consolidated into `BOM.md` and project documents.
- Future parallel assignments may split electrical/firmware interface validation, propulsion data, and CAD fit review once the candidate component baseline is chosen. These are opportunities only, not running agents.

## Blockers

- Hover altitude/position measurement method and the “small disturbance” magnitude/method are open. No flight test is authorized or recorded by this status.
- Candidate motor/prop interface is not confirmed. Exact combination thrust/current/temperature data is missing; the 20 A ESC label alone does not prove margin.
- Flight-controller outer dimensions, exact board revision, receiver firmware, and electrical input limit need confirmation before package freeze.
- Printed mass is a planning range (20–45 g for current concept), not slicer output. All-up mass estimate is 137–176 g; no assembled mass or CG measurement exists.
- Candidate BOM leaves $43.12 under $300 before shipping/tax. Delivered cost and any small setup/consumable omissions remain unknown.
- No hardware purchase, assembly, bench-test result, custom-control simulation, or flight-test evidence is recorded.

## Next Priorities

1. **Close the indoor acceptance measurement method.** Choose suitable means to measure altitude, attitude, and position; define a repeatable small disturbance and the controlled-area boundary. This is needed before a meaningful hover acceptance test.
2. **Close propulsion and battery interfaces.** Verify motor-to-prop retention, exact voltage compatibility, and current/thrust/thermal margin. Independent research on motor data and FC limits can proceed in parallel.
3. **Reconcile the CAD to selected hardware.** First address the battery package mismatch, then the FC outline, motor leads, prop swept envelope, arm/mount details, and clearances. Refresh slicer-based mass using the intended print profile.
4. **Refresh the complete delivered BOM.** Confirm variants, in-stock state, shipping, tax, and remaining accessories against the $300 target before ordering.
5. **Continue the design review and staged controls plan.** Update architecture and test procedures when interfaces are closed; begin the custom controller with a documented dynamics model and simulation, while keeping first flight on established commercial firmware.

## Approval Notes

The lead-approved hover performance targets and staged controls sequence are recorded in `REQUIREMENTS.md` and `DESIGN_DECISIONS.md`. Hardware selection, final acceptance measurement details, CAD release, procurement, physical powered tests, and flight readiness remain open decisions. Routine document and analysis work within the existing scope does not require a new approval request.
