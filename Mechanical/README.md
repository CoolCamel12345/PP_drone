# PP Drone — Mechanical Concept Sprint (PRELIMINARY)

Four distinct quadcopter airframe concepts, each as Blender visual geometry (renders, STL) and preliminary parametric FreeCAD geometry (STEP, STL). **Conceptual only: nothing is structurally analysed, tolerance-checked, manufacturing-ready, airworthy or flight-approved.** Hardware dimensions are candidate/placeholder values from `BOM.md`. Existing `outputs/quad_rev_a.scad` and all simulation files were left untouched.

Start here: `renders/overview_four_concepts.jpg`, then `renders/concept_X/concept_X_contact_sheet.jpg`, then `comparison/ENGINEERING_COMPARISON.md`.

| Concept | Idea |
|---|---|
| A Compact Tactical | faceted two-half shell, integral swept arms, rear-loading battery pod, stilt feet |
| B Modular Industrial | two-plate chassis clamping replaceable arms, bolt-on motor cassettes, top service hatch, strapped battery tray, bolt-on skids |
| C Aerospace Minimalist | single skeletal plate, transverse dorsal battery in the prop-free corridor, underslung FC pod, skid rails |
| D Protective / Robust | armoured hull, roll arches, perimeter prop-guard hoops on under-blade spokes, tall legs |

## Layout
| Folder | Contents |
|---|---|
| `renders/concept_X/` | 5 views per concept (3/4 perspective, top, side, exploded, detail) at 1920x1080, plus contact sheet; `renders/overview_four_concepts.jpg` |
| `blender/` | `PPDrone_Concept_X.blend` (assembled + exploded collections, studio, cameras) |
| `freecad/concept_X_*/` | `PPDrone_Concept_X_Master.FCStd` (Params spreadsheet, constrained sketches, PartDesign bodies, assembly), validation JSON/TXT |
| `step/` | STEP of each FreeCAD master assembly |
| `stl/concept_X/` | printed parts: `X_*.stl` from Blender (assembled-position frame), unprefixed `*.stl` from FreeCAD (part-local frame) |
| `comparison/` | `ENGINEERING_COMPARISON.md`, metrics and validation JSON per concept |
| `design_notes/` | `CONCEPT_SPEC.md` (shared spec), `freecad_notes_X.md` |
| `scripts/` | `blender/` (library, concept scripts, render/validate runners), `freecad/` (build + validation scripts), `make_sheets.py`, `make_comparison.py` |
| `PROGRESS_LOG.md` | work log, decisions, assumptions, problems, remaining work |

## Rebuild
- Blender (5.3): `Blender -b --python scripts/blender/run_concept.py -- B` (add `lowres`, `norender`, or `only=2,3,5`); `scripts/blender/render_all.sh`; mesh validation `validate_meshes.py -- B`.
- FreeCAD (26.3): `scripts/freecad/run.sh`, `validate.sh X`.
- The Blender and FreeCAD models follow the same concept architecture but **differ in layout details** (see comparison section 4). Reconcile before treating either as the master.
