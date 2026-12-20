# Codex and AI Contributor Instructions — PP Drone

## Authority and approvals

- Treat [MISSION.md](MISSION.md) as the project-lead-owned source of intent. Do not rewrite it or change mission scope without an explicit request from the project lead.
- [REQUIREMENTS.md](REQUIREMENTS.md) and [TEST_PLAN.md](TEST_PLAN.md) require project-lead approval. Draft and recommend changes, but label them proposed until approved.
- [ARCHITECTURE.md](ARCHITECTURE.md), [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md), and [PLAN.md](PLAN.md) are collaborative/proposed work products. Record meaningful tradeoffs, assumptions, open decisions, and evidence.
- Never claim a requirement, test, review, standard, safety property, or flight result is approved/passed unless the project lead or retained objective evidence establishes that status.

## Engineering behavior

- Use requirement IDs and preserve traceability from mission to design, implementation, test, and evidence. Make requirements measurable/verifiable; identify TBD values instead of inventing acceptance criteria.
- Separate verified facts, manufacturer claims, estimates, assumptions, and recommendations. Cite primary manufacturer, regulator, standards-body, or institutional sources for material technical claims. Date volatile data such as price, stock, firmware, and regulations.
- Cite standards accurately by designation, revision, scope, and intended use. Do not imply access to paywalled text or claim compliance based only on a summary page.
- Treat the current aircraft as an educational prototype. Do not describe it as airworthy, production-ready, certified, or safe for flight without specific evidence and project-lead approval.
- Do not invent compatibility, propeller performance, thrust/current margin, structural allowables, print properties, firmware support, or legal permissions. State what is and is not verified.
- Preserve current project-lead direction: first project is a buildable quadrotor with off-the-shelf electronics, open props, a $300 target, initial indoor low-disturbance 30-second hover criteria, PLA initial printed material, and future tiltrotor/eVTOL as a later goal. User-approved requirements are recorded in REQUIREMENTS.md; if direction changes, update controlled docs and decision records.
- Keep baseline vendor-supported flight behavior distinct from the custom PID learning goal. Do not recommend flying unvalidated custom control code. Require staged simulation/bench/readiness and explicit project-lead flight approval.
- For safety-sensitive work, surface foreseeable hazards and define test gates. Do not autonomously purchase, fly, or perform external account actions without user authorization.

## Software, CAD, and data

- Use clear units in filenames, variable names, drawings, and tables. Default to SI; include imperial units only when a source or component interface requires them.
- Keep CAD parametric where practical. Name parameters and document assumptions. Distinguish concept geometry from released dimensions and manufacturing instructions.
- Keep wiring maps consistent with actual component revisions, pin labels, connector keying, and polarity. Call a drawing a logical map if it is not an electrically connected KiCad netlist.
- Place source code, scripts, and CAD automation in src/; automated checks in tests/; raw data in data/; processed plots/reports/test records in reports/.
- Preserve raw experimental data. Record configuration, software version, date, conditions, and processing steps.
- Do not add tests unless asked to test/verify. When a deliverable explicitly requires verification, perform and report the requested check.

## Repository and change control

- Keep changes focused. Do not add credentials, tokens, private keys, or unrelated files.
- Before committing, inspect the diff and repository status. Use concise commit messages. Do not rewrite history or force-push without explicit authorization.
- When requirements or assumptions change, update downstream architecture/plan/test links and identify affected evidence. Record changes to trade/baseline in DESIGN_DECISIONS.md.
- The project lead owns approval of requirements, test criteria, design freezes, and flight readiness.

## Project Management and Agentic Execution

- Start each project session by reading [PROJECT_STATUS.md](PROJECT_STATUS.md), then inspect the source documents and repository evidence needed for the current task. Maintain awareness of the mission, current development phase, priorities, dependencies, and outstanding work.
- Break substantial objectives into smaller tasks with concrete deliverables and completion evidence. Keep actual assignments, status, dependencies, and expected deliverables current in `PROJECT_STATUS.md`.
- Delegate independent work to specialized subagents when parallel execution is useful and permitted by the active session instructions. Keep dependent work coordinated; consolidate findings, check sources, and resolve conflicting recommendations before reporting a conclusion.
- Distinguish actual active agents from proposed roles or future opportunities. Never claim an agent is assigned, running, or complete unless it was actually launched and its status is known. Record no active agents when none are running.
- Continue useful independent work when one task is blocked. Record the specific blocker and any dependent tasks without treating unresolved decisions as approved.
- Identify decisions that need project-lead approval, and preserve the approval gates in this file and the engineering workflow. Do not request approval for routine, reversible work that is within the approved scope.
- After substantial work sessions, update `PROJECT_STATUS.md` with concise, evidence-based changes. Use it to answer project-rundown requests. When the project lead says “continue,” use its next priorities to select and execute the highest-value work within existing approvals and constraints.
- Keep `PROJECT_STATUS.md` a concise snapshot, not an activity log. Do not invent completed work, active agents, verification results, or approvals.
