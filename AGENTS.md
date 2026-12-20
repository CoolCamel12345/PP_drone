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
- Preserve user-selected constraints: first project is a simple quadrotor, off-the-shelf electronics, open props, $300 budget target, outdoor visual-line-of-sight learning, 3-minute target, PLA initial printed material, and future tiltrotor/eVTOL as a later goal. If user direction changes, update controlled docs and decision records.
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
