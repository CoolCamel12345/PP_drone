#!/bin/zsh
# Rebuild everything. Set CB_ROOT to build in a copy of the tree. PY must have matplotlib, numpy, openpyxl.
D="$(cd "$(dirname $0)" && pwd)"
PY=${PY:-python3}
$D/fc.sh $D/build_parts.py
$D/rebuild_assembly.sh
$D/fc.sh $D/export_assembly_step.py
$D/fc.sh $D/inspect_assembly.py
$D/fc.sh $D/inspect_paths.py
$D/fc.sh $D/extract_views.py
$PY $D/make_drawings.py
$PY $D/make_bom.py
$D/fc.sh $D/verify_all.py
$PY $D/make_docs.py
$D/blender/run.sh
