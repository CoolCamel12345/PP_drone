# Motor fit research agent

**Role:** resolve XING2 1404 mounting pattern, height, shaft and prop-hub geometry from public sources; recommend CAD values.
**Linked requirement IDs:** [[REQUIREMENTS]] (mechanical/propulsion interfaces, none edited); see [[BOM]], [[UNRESOLVED_INTERFACES]]
**Status:** complete - updated 2026-12-21
**Launched by / session:** coordinator session, 2026-12-21

## Findings / Drafts
- Frame pattern is a 9 mm bolt circle (4x M2), measured from the manufacturer drawing; not a 9x9 square. CB05 must change.
- 18.4 mm includes shaft; base-to-bell-top is 13.5 mm. Pin (1.5 x 4) drawn on the base side: medium-low confidence.
- Gemfan 3016 1.5 mm: press-fit, 5.5 mm centre, no hub diameter or holes published.
- Report: [[reports/motor_fit_research_2026-12-21]]; JSON: reports/motor_fit_params_2026-12-21.json.

## Blockers
- None. Caliper check on delivered motor needed (checklist in report). iFlight EU and GetFPV pages blocked fetch (403/429).
