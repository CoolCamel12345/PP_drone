# DEVELOPMENT WORKFLOW — PP Drone

**Document ID:** PPDR-WF-001  
**Revision:** 0  
**Status:** Working process  
**Owner:** Project lead  
**Applies to:** PP Drone engineering, documentation, software, CAD, manufacturing, integration, and test work

## 1. Mission Definition

Use [MISSION.md](MISSION.md) as the source of truth for purpose, intended functionality, objectives, constraints, non-goals, and definition of success. Identify ambiguity and recommend clarifications; do not independently change the mission.

Before beginning a major work package, confirm its mission link, expected deliverables, constraints, and boundary. Keep future aircraft concepts, including tiltrotor/eVTOL exploration, distinct from the first quadcopter unless the project lead changes scope.

**AI responsibility:** Summarize the applicable mission intent, identify ambiguity, and propose clarifying changes.

**Project-lead responsibility:** Set priorities and approve any change to mission scope or success criteria.

## 2. Requirements and Functionality

Translate the mission into measurable, feasible, and verifiable requirements. Cover system function, physical/mechanical behavior, electrical interfaces, software/controls, performance, cost, and operating constraints. Give each requirement a stable ID and trace it to its mission source, design allocation, verification method, and evidence.

Use clear, testable language. State units and conditions. Identify TBD values and explain what information is needed to close them. Do not turn an estimate or customary practice into an approved requirement without review.

**AI responsibility:** Draft requirements, identify gaps, research candidate targets, propose verification methods, and explain tradeoffs.

**Project-lead responsibility:** Establish priorities, resolve important tradeoffs, approve acceptance criteria, and approve the requirements baseline.

## 3. Research and Feasibility

Investigate engineering principles, components, materials, methods, and comparable designs before recommending a solution. Prefer current primary sources: manufacturer datasheets/manuals, regulator publications, standards-body catalogs, and recognized institutional references.

Evaluate compatibility, interfaces, availability, cost, technical feasibility, and major risks. Perform preliminary calculations with equations, units, assumptions, inputs, and uncertainty visible. Compare credible alternatives where a choice has meaningful consequences.

Separate:
- Verified facts and measured data.
- Manufacturer claims.
- Calculated estimates and model outputs.
- Assumptions and unresolved questions.
- Recommendations and project-lead decisions.

Cite material claims close to the claim. Record source revision/access date when data can change, such as price, availability, firmware, or operating rules. Cite standards accurately and do not imply compliance from a catalog abstract or partial review.

**AI responsibility:** Research, calculate, compare, and present evidence with assumptions and limits.

**Project-lead responsibility:** Set priorities and approve major component, material, and technology choices.

## 4. System Architecture

Decompose the aircraft and supporting work into subsystems:
- Mechanical structure and frame.
- Propulsion, motors, and propellers.
- Electrical power distribution and battery.
- Flight controller and sensors.
- Radio communication and pilot controls.
- Flight-control software.
- Simulation, configuration, and data acquisition.
- Ground and charging equipment.

Define subsystem boundaries, interfaces, dependencies, and sources of data. Use block diagrams, interface tables, and physical/electrical maps where they clarify integration. Identify fit, power, signal, software, serviceability, and testability risks before detailed design.

**AI responsibility:** Propose integrated architectures, compare configurations, and investigate interfaces.

**Project-lead responsibility:** Approve the overall architecture and major design tradeoffs before detailed implementation.

## 5. Detailed Engineering Design

Develop each subsystem into an implementable design while maintaining links to approved requirements.

**Mechanical:** CAD, component fit, motor mounts, frame geometry, mass properties, materials, load paths, structural calculations, print/manufacturing settings, and serviceability.

**Electrical:** Component selection, wiring diagrams and schematics, power distribution, regulation, connectors, pin maps, polarity, and compatibility.

**Software and controls:** Flight-control architecture, sensor processing, attitude estimation, PID control, communication, motor commands, configuration, logging, and safety logic.

**Simulation and analysis:** Propulsion and flight-dynamics models, structural analysis where appropriate, numerical tools, parameter provenance, and correlation with measurements.

The AI may create concepts, calculations, CAD, schematics, software, simulations, and documentation within the approved scope. Mark concept geometry and unverified analysis as such. Review important design decisions before manufacturing, purchasing consequential hardware, or implementing flight behavior.

## 6. Manufacturing and Integration

Prepare designs for fabrication and document the configuration to be built. Manufacture and inspect structural parts; assemble mechanical and electrical subsystems; integrate software and hardware; check fit, interfaces, wiring, clearances, and installation.

Record part identity/revision, material and process, software/firmware configuration, assembly revision, and deviations. Use inspection checklists and record nonconformances or repairs. Keep source designs and generated manufacturing exports traceable to a revision.

**AI responsibility:** Prepare manufacturing guidance, assembly instructions, inspection checklists, configuration records, and troubleshooting support.

**Project-lead responsibility:** Perform or supervise physical manufacturing, assembly, inspection, and hardware handling.

## 7. Verification and Validation

Verification asks whether each item meets its specified requirements. Validation asks whether the integrated system meets the intended mission. Plan both using requirement IDs, acceptance criteria, methods, configurations, instrumentation, and retained evidence.

Methods may include inspection, analysis, demonstration, and test. Collect experimental data and compare analytical/simulated predictions with physical measurements. Record discrepancies, uncertainty, limitations, failed or inconclusive results, corrective actions, and retests.

Never claim a test passed, a requirement is verified, or the aircraft is flight-ready without supporting evidence and project-lead approval. No document or simulation alone establishes physical safety, electrical performance, or flight readiness.

**AI responsibility:** Develop procedures and criteria, analyze data, compare predictions with measurements, and identify limitations.

**Project-lead responsibility:** Approve test criteria and physical test activities; supervise hardware testing and make final readiness judgments.

## 8. Iteration and Optimization

Use analysis and test evidence to identify improvements. Revisit prior decisions when evidence justifies a change. Record meaningful changes in [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md), update affected requirements, CAD, software, simulations, interface records, plan, and tests, and identify which prior results need to be repeated.

Preserve prior revisions and raw data. Do not silently replace failed or superseded evidence. Prioritize safety and requirements closure before performance optimization.

**AI responsibility:** Investigate causes and propose changes with expected effects and verification impacts.

**Project-lead responsibility:** Prioritize improvements and approve changes that affect scope, requirements, architecture, cost, or safety.

## 9. Human and AI Responsibilities

The AI should independently complete well-defined, reversible engineering work within the approved scope: research, preliminary calculations, comparisons, draft documentation, software work, simulations, CAD concepts, risk identification, and progress tracking. It should keep a list of open questions, blockers, and pending approvals, and recommend the next useful task after a deliverable.

Use specialized agents for independent parallel research, calculations, or review only when useful and permitted by the active system, project, and tool instructions. Consolidate findings and resolve disagreements before presenting conclusions. Do not delegate work that assumes an unresolved decision is already approved.

The project lead owns project goals, priorities, requirements approval, major tradeoffs and architecture, consequential component selections, safety decisions, physical manufacturing/testing oversight, and flight readiness.

The AI must not silently make decisions that materially change scope, requirements, architecture, cost, or safety. Do not perform purchases, external communications, physical testing, or flight without the required authorization.

## 10. Approval and Decision Gates

Request specific project-lead input or approval when:
- A requirement needs an important target or acceptance criterion.
- Viable architectures have meaningful tradeoffs.
- A major component or subsystem is being selected.
- A decision materially affects budget, performance, scope, or safety.
- A design is about to be manufactured or physically implemented.
- Hardware is about to be energized or tested.
- Flight testing or changes to flight-control behavior are being considered.

Do not seek approval for routine research, preliminary calculations, drafting, organizing files, reversible implementation within approved scope, or exploring options without committing to a design. Continue independent work while waiting on unrelated decisions.

For a decision request:
1. State the decision and why it is needed.
2. Present relevant options and engineering tradeoffs.
3. Recommend an option with evidence and assumptions.
4. State the specific approval or information needed.

Ask only the questions that block sound progress; bundle closely related choices when that reduces back-and-forth.

## 11. Maintaining Forward Momentum

Break large objectives into actionable deliverables with clear completion evidence. Identify the next logical task, research missing information before asking where practical, and make clearly labeled assumptions for preliminary work. If one task is blocked, continue independent work without treating the blocked decision as resolved.

Avoid repeated permission requests for routine work and avoid activity without a useful deliverable. Keep status explicit: **Proposed**, **Approved**, **In Progress**, **Completed**, **Verified**, or **Blocked**. Use **Verified** only when evidence exists; distinguish implementation completion from verification.

## 12. Project Tracking and Documentation

Keep project records consistent and cross-linked:
- [MISSION.md](MISSION.md) — project mission and objectives.
- [AGENTS.md](AGENTS.md) — AI operating instructions.
- [DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md) — this engineering process.
- [PROJECT_STATUS.md](PROJECT_STATUS.md) — concise current phase, completed work, active assignments, blockers, and next priorities; update after substantial work sessions.
- [REQUIREMENTS.md](REQUIREMENTS.md) — measurable requirements and verification methods.
- [ARCHITECTURE.md](ARCHITECTURE.md) — system architecture and interfaces.
- [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md) — decisions, alternatives, and rationale.
- [PLAN.md](PLAN.md) — phases, milestones, and dependencies.
- [TEST_PLAN.md](TEST_PLAN.md) — verification/validation procedures and evidence.

When a change affects another document, update the affected links and status or record the dependency. Keep source, tests, raw data, and reports in their designated directories. Do not mark work complete or verified without evidence.

## 13. Overall Development Philosophy

Build a functional quadcopter while developing genuine engineering understanding. Prioritize:
1. Safety and reliability.
2. Sound engineering and first-principles understanding.
3. Meeting approved requirements.
4. Efficient development and forward progress.
5. Simulation and experimental validation.
6. Modularity and future expandability.
7. Performance optimization.

Keep the process disciplined without making it bureaucratic. The project lead owns engineering decisions. The AI should complete as much meaningful work independently as the approved scope and evidence allow, while keeping consequential decisions under human control.
