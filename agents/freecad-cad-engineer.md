# Agent scratchpad: freecad-cad-engineer
- Role: build preliminary parametric FreeCAD geometry for the four PP Drone mechanical concepts.
- Launched: 2026-12-20 (mechanical design sprint).
- Spec: Mechanical/design_notes/CONCEPT_SPEC.md
- Status: complete (2026-12-20)
- Files created: Mechanical/scripts/freecad/{ppd_helpers,ppd_common,build_concept_A..D,validate_concept,verify_exports}.py, run.sh, validate.sh, _runner.py; Mechanical/freecad/concept_*/PPDrone_Concept_X_Master.FCStd + validation_X.json/.txt; Mechanical/step/PPDrone_Concept_X_Master.step; Mechanical/stl/concept_X/<part>.stl (unprefixed names); Mechanical/design_notes/freecad_notes_A..D.md; Mechanical/freecad/export_verification.json.
- Problems: FreeCAD 26 uses AttachmentSupport/SideType (Support/Midplane deprecated); pocket direction conventions needed Reversed; a self-intersecting inner polygon in the C skid loop was caught by STL manifold check and fixed; spec envelopes for A/B/C needed deviations (recorded in notes).
- Remaining: fillets/chamfers are sparse; guard support (D) and hatch clearance (B) need redesign; no real hardware dimensions; nothing structurally analysed; Blender model and FreeCAD geometry are not dimensionally cross-checked.
