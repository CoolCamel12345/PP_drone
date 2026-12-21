# Thrust-stand agent

**Role:** design a low-cost mostly printed motor/propeller thrust stand (XING2 1404 3000KV + Gemfan 3016, 3S) with CAD, firmware, logger/analysis and procedure. Scope: `ThrustStand/` only.
**Linked requirement IDs:** [[REQUIREMENTS]] PERF-006 (margin, TBD); risks R-04, R-19, R-02; see [[ThrustStand/README]], [[BOM]], [[reports/propulsion_margin_2026-12-21]]
**Status:** complete - updated 2026-12-21
**Launched by / session:** coordinator session, 2026-12-21

## Findings / Drafts
- Proposed design, nothing printed, nothing run on hardware. See [[ThrustStand/README]] and [[ThrustStand/PRINT_LIST]].
- CAD: 6 printed parts, valid single solids, STLs closed (two independent checks), no interference. Placeholders [VERIFY]: load-cell hole pattern, motor frame pattern (re-verified by another agent), motor body height.
- Software tested on synthetic data only; firmware untested and uncompiled.
- Test equipment cost about $77 to $88 incl. estimates ($28.85 published page prices); outside the aircraft $300 target unless lead decides otherwise.

## Blockers
- None for deliverables. Print/purchase waits on: motor pattern verification, load-cell dimensions, project-lead approvals (ESC route, abort limits, A/B grille test).
