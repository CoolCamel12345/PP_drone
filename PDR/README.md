# PP Drone: Preliminary Design Review package (v0.1, 2026-12-20)

Status: **proposed for supervisor review**. Nothing here is an approval, a pass, or a flight clearance. See [[PROJECT_STATUS]] and [[DESIGN_DECISIONS]] (DD-015, proposed).

| Deliverable | File |
|---|---|
| Presentation (104 slides: main body plus appendix (drawing sheets B1-B8, component cards C)) | `PP_Drone_PDR.pptx` |
| PDF export | `PP_Drone_PDR.pdf` |
| Engineering BOM workbook (BOM, budget with formulas, shipping, procurement, mass, printed parts, open specs, sources) | `PP_Drone_PDR_BOM.xlsx` |
| New diagrams (11 PNG) | `figures/diagrams/` |
| Simulation figures (7 PNG) | `figures/sim/` |
| New Blender renders, annotated and dimension views | `renders/`, `blender/PDR_Concept_B_scene.blend` |
| Printed-part drawings (8 sheets, mm, third-angle; A3 printable PDF) | `PP_Drone_B_Part_Drawings.pdf`, `mechanical/drawings/` |
| Modularity, layout comparison, integration findings | `supporting/mechanical/` |
| Component photos/cards, integration renders and plan overlays | `figures/components/`, `renders/integration/`, `figures/diagrams/14*` |
| Calculations and assumptions | `supporting/calculations/`, `supporting/assumptions/` |
| Component research and source register (31 sources, accessed 2026-12-20) | `supporting/research/`, `supporting/sources/` |
| Build scripts (deck, diagrams, BOM, renders) | `scripts/` |

## Important caveats
- The **PDF is produced by an independent renderer** (reportlab) from the same slide objects as the PPTX. Open the PPTX in PowerPoint or Keynote and check it, because it was not opened in either.
- Prices are displayed retailer prices on 2026-12-20; shipping is mostly estimated.
- Simulation results use an assumed 0.350 kg plant and a 1606 3900KV 4S propulsion table, not the build. See risk R-02.
- Hardware envelopes in the CAD and renders are placeholders. No structural analysis exists. Nothing is manufacturing-ready.

## Rebuild
`PDR/scripts/build_deck.py` rebuilds the PPTX and PDF (needs python-pptx, reportlab, pillow, pymupdf). `build_bom_xlsx.py` rebuilds the workbook from `bom_data.py`. Clear `PDR/build/img/` after changing a figure, because processed images are cached.
