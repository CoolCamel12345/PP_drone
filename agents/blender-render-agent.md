# Blender render agent (PDR)

**Role:** Render/visualise Concept B for the PDR (views, callouts, dimension sheets, lineup, component ID, CG estimate). Read-only on Mechanical/ and Simulation/.
**Linked requirement IDs:** [[REQUIREMENTS]] - none claimed; see [[DESIGN_DECISIONS]] DD-015 (proposed)
**Status:** complete - updated 2026-12-20
**Launched by / session:** PDR coordinator session, 2026-12-20

## Findings / Drafts
- Scripts: `PDR/scripts/blender/` (pdr_common, pdr_render_B, pdr_annotate_B [PIL], pdr_lineup, pdr_cg_B, pdr_render_freecad_B) and `PDR/scripts/freecad/export_assembly_stl_B.py`.
- Outputs: `PDR/renders/B/`, `PDR/renders/concepts_lineup.png`, `PDR/renders/renders_manifest.json`, `PDR/blender/PDR_Concept_B_scene.blend`.
- CG/inertia: `PDR/supporting/calculations/cg_inertia_concept_B.{md,json}` - PRELIMINARY placeholders, not validated.
- Dimensions drawn are measured from the Blender concept geometry; hardware dims are BOM.md placeholders.
- The FreeCAD master differs from the Blender concept (flat disc props, battery between plates, no tray/strap/struts).

## Blockers
- None.
