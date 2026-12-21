# Component research agent

**Role:** verify and deepen the component data behind [[BOM]] against manufacturer and retailer pages for the PDR; no purchases or account actions.
**Linked requirement IDs:** [[REQUIREMENTS]] (cost target, 3S open-prop architecture); see [[ARCHITECTURE]] and [[DESIGN_DECISIONS]]
**Status:** complete — updated 2026-12-20
**Launched by / session:** PDR coordinator session, 2026-12-20

## Findings / Drafts
- Outputs: `PDR/supporting/research/component_research.md`, `PDR/supporting/research/component_data.json`, `PDR/supporting/sources/source_register.md`.
- Verified (manufacturer drawing): XING2 1404 3000KV full 4030-prop / 16 V test table; 1.5 mm shaft with 4 mm protrusion; 9x9 mm M2 pattern. Verified (manufacturer page): AIO specs, pad labels in wiring image, included accessories, three variants (only ICM42605/F405 in stock).
- Motor price: $14.07 displayed on the 3000KV page; [[MOTOR_TRADE_0702_1404]] used the struck-through $15.99.
- No published 3-inch / 3S thrust-current data found for XING2 1404 3000KV.
- Unverified: matched thrust/current, prop retention, AIO outline/height/hole diameter/motor pad labels, battery balance plug, charger US plug/price, delivered costs.
- Ancillary candidates are priced but all remain candidates; heat-set insert source and battery pad not found.

## Blockers
- BETAFPV support CLI article and Robitronic page blocked by bot challenges; RDQ/RadioMaster shipping policy pages did not render. No resolver needed unless the lead wants manual checks.
