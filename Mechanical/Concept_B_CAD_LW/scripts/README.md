# Concept B CAD scripts

Requires FreeCAD 26.3 (`freecadcmd`), Blender 5.x, and a Python with matplotlib, numpy, openpyxl (set `PY`). `CB_ROOT` overrides the tree root so everything can be rebuilt in a copy.

- `cb_params.py` master parameters (single source). `cb_parts.py`/`build_parts.py` build the part files, STEP and STL.
- `cb_assembly_data.py`, `build_assembly.py`, `finalize_assembly.py`, `rebuild_assembly.sh` build and solve the native assembly.
- `export_assembly_step.py` whole-assembly STEP. `inspect_assembly.py`, `inspect_paths.py` checks into `docs/*.json`.
- `extract_views.py` + `make_drawings.py` drawings. `make_bom.py` BOM. `make_docs.py` INSPECTION/JOINTS/VERIFICATION. `verify_all.py` verification.
- `blender/run.sh [only=01,02]` renders. `build_all.sh` runs the lot.

Changing a dimension: edit `cb_params.py`, run `build_all.sh`. Editing only a Params sheet inside an FCStd changes that file only.
