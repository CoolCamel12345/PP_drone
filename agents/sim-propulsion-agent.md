# sim-propulsion-agent

**Role:** Re-baseline the simulation to Concept_B_CAD_LW mass/inertia/estimated propulsion (R-02), refresh thrust margin (R-04/R-19); two web-only sub-researchers did the PERF-003 proposal and Amazon sourcing. Research/analysis only; no purchases, no controlled-document edits.
**Linked requirement IDs:** [[REQUIREMENTS]] PERF-003, PERF-006, SW-005
**Status:** complete - updated 2026-12-21
**Launched by / session:** project lead via coordinator session, 2026-12-21

## Findings / Drafts
- Printed LW mass 75.26 g at 100% infill (CAD). All-up 139-240 g by scenario; CAD fasteners in steel are ~43.5 g (nylon 6.3 g): biggest hidden mass. Old sim 350 g.
- No published matched 3S 1404+3016 thrust data: two estimates (75.6 gf vs 99-196 gf per motor), T/W 1.26-5.6. ESTIMATES, not data.
- Sim (v2 gains) stable in all 32 configs; hover command 0.39-0.86; 2 s settling fails only in heaviest/weakest corner with a larger kick.
- Files: [[reports/simulation_rebaseline_2026-12-21]], [[reports/propulsion_margin_2026-12-21]], [[reports/perf003_disturbance_proposal]] (PROPOSED), [[reports/amazon_sourcing_2026-12-21]], data/rebaseline_2026-12-21/.

## Blockers
- Amazon blocked automated fetches (HTTP 503): no Amazon prices retrieved.
