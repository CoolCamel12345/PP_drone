# CAD exports (STEP) for SolidWorks

Units millimetres. Generated 2026-12-20 from the FreeCAD masters; open `PPDrone_ConceptB_Assembly.step` in SolidWorks (File > Open, STEP AP214/AP203) for the whole assembly, or `parts/*.step` for single parts.

| Folder | Source | Notes |
|---|---|---|
| `Concept_B_Original/` | `Mechanical/Concept_B_CAD/` | Skids, rectangular arms, 3 mm solid plates, solid tray floor. 114 solids. |
| `Concept_B_Lightweight/` | `Mechanical/Concept_B_CAD_LW/` | No skids, tapered I-section arms, 2.4 mm honeycomb plates, honeycomb tray. 106 solids (adds 2 strap placeholders). Proposed, not approved. |

- The assembly STEP is a flat set of solids in assembled positions (no joints or mates carry over); each part is a separate solid. It contains printed parts, fasteners and purchased-part placeholder envelopes (motor, battery, AIO board, XT30, capacitor). Propellers (disc envelopes and cosmetic models) are excluded.
- Purchased parts are simple envelopes from published dimensions, not manufacturer models. Fastener lengths, strap and wiring are assumptions.
- Native FreeCAD files (parametric masters) are in the `parts/` and `assembly/` folders under each `Mechanical/Concept_B_CAD*` folder, tracked in git. Cosmetic prop models: `Mechanical/Concept_B_CAD*/parts/PH02v_*`.
- No stress analysis, print test or tolerance data exists. Honeycomb ribs are 1.4 to 1.6 mm and the border 1.2 mm: verify before relying on them. Not approved, not flight-ready.
