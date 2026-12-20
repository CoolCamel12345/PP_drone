# Development Plan — PP Drone

**Document ID:** PPDR-PLAN-001
**Revision:** 2
**Status:** Simulation scaffold is under development in Phase 3; project lead approved the 30 s indoor hover target and staged controls sequence on 2026-12-20
**Target duration:** 1–3 months, subject to parts, test access, and review decisions
**Related:** [MISSION.md](MISSION.md), [REQUIREMENTS.md](REQUIREMENTS.md), [TEST_PLAN.md](TEST_PLAN.md)

## 1. Planning principles

Progress through reviewable gates. Each phase produces a controlled configuration and evidence for the next phase. No phase completion automatically authorizes powered testing or flight. Requirements and tests remain traceable by ID. The project lead approves requirements and test readiness; AI may propose work products but cannot approve them.

## 2. Phases, outputs, and gates

| Phase | Work | Required outputs | Exit gate / dependency |
|---|---|---|---|
| 0 — Mission and requirements baseline | Approved scope and initial 30 s indoor hover criteria are recorded; close disturbance definition, measurement method, and remaining non-performance requirements | Updated REQUIREMENTS.md; requirement-to-verification map; initial risk review | Project lead reviews remaining open criteria and baseline; no design freeze implied |
| 1 — Component and architecture trade | Confirm component revisions, compare propulsion options, estimate delivered cost, close controller/custom-code options, map interfaces | Reviewed BOM and cost roll-up; dimensioned interfaces; decision records | Propulsion feasibility and custom-control route credible; no unresolved critical interface |
| 2 — Airframe concept and detailed design | Establish load paths, motor/FC/battery interfaces, arm joint, print orientation, fasteners, clearances, mass/CG estimate, service procedure | Parametric CAD; part drawings/dimensions; preliminary structural calculations; assembly notes; design review | CAD review closes fit/clearance and critical dimension questions; assumptions stated |
| 3 — Simulation and controls development | Create a modular propulsion/rigid-body/controller scaffold; establish coordinate/API contract; add repeatable simulations and plots; validate against supplied reference data; later compare against physical measurements | MATLAB source under Simulation/MATLAB/; centralized config; unit tests; scenario plots/logs; assumptions and traceability | MATLAB suite and scenarios run; model limits documented; controller passes reviewed simulation checks; measured calibration is separate and requires physical data |
| 4 — Fabrication and props-off integration | Print and inspect structure; assemble without props; validate polarity, radio, sensor, motor mapping, arming/disarming, failsafe | As-built record; inspection sheet; wiring photos; configuration backup; test records | Applicable bench checks pass; no open critical discrepancy; test lead approves next powered step |
| 5 — Ground/propulsion characterization | Conduct approved motor/propulsion checks with suitable secure equipment; record thrust/current/voltage/temperature; evaluate vibration and joints | Data under data/; procedures/results under reports/; updated model and mass properties | Measured margin meets approved requirements; structure/electrical system acceptable for flight review |
| 6 — Flight readiness and initial flight | Review configuration, site, weather, operating rules, pilot/observer duties, emergency actions, and criteria; conduct incremental controlled flights | Readiness record; flight log; raw data; discrepancy list; post-flight inspection | Requirements passed or dispositioned; no unresolved safety-critical discrepancy; explicit flight approval |
| 7 — Custom PID demonstration and iteration | After commercial-baseline path is understood, test custom controller via simulation/HIL/props-off steps and only then separate approved flight test if suitable | Source revision, build/config record, logs, plots, change record | Custom-control requirements demonstrated with reproducible evidence; model updated; next iteration justified |

## 3. Dependencies and critical path

    Approved hover/control objectives
      -> remaining measurement and risk details
        -> propulsion/controller trade and physical measurements
          -> airframe CAD and interface freeze
            -> fabricate and props-off integration
              -> propulsion/structural evidence
                -> flight-readiness review -> baseline flight

Simulation/model work can proceed in parallel after architecture and the measurement plan are stable. The initial scaffold is present in `Simulation/MATLAB/`, but MATLAB/Octave was unavailable in the implementation environment and no tests or scenarios have been executed. Custom PID flight use is a separate branch after simulation, bench/HIL, and a dedicated readiness review.

## 4. Deliverable and configuration management

- Keep requirements, architecture, decisions, plan, test procedures, and AI instructions in their corresponding root Markdown files.
- Put CAD automation and code in src/; executable checks in tests/; raw measurements and immutable exports in data/; processed plots and reviewed records in reports/.
- Record part manufacturer/model/revision, firmware, print material/process, battery identity/condition, and file commit for every test configuration.
- Use version control for source and documentation. Do not commit credentials, private tokens, or unreviewed large binary captures.
- Update traceability/evidence after each test campaign; record failed or inconclusive results rather than silently replacing them.

## 5. Schedule proposal

A 1–3 month target is plausible only if controller and propulsion choices remain available and custom PID scope stays bounded. Use phase exits rather than calendar dates as controls. At each review, estimate remaining work and identify blockers. Schedule pressure does not justify skipping safety, verification, or approval gates.

## 6. Reference practice

This plan follows staged architecture, integration, verification, validation, and traceability guidance in the [NASA Systems Engineering Handbook](https://www.nasa.gov/reference/systems-engineering-handbook/). It is scaled for an educational prototype and does not claim compliance with a NASA process or aviation certification standard.
