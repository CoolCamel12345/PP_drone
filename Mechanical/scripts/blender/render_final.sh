#!/bin/bash
# Final pass: B full rebuild+render, A/C/D re-render views 2,3,5 (new exposure/detail cameras), then mesh validation.
cd "$(dirname "$0")/../.."
S=/private/tmp/claude-501/s/211838393208/scratchpad
B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b --python scripts/blender/run_concept.py -- B > $S/fB.log 2>&1; echo "B rc=$?"
for t in A C D; do $B -b --python scripts/blender/run_concept.py -- $t only=2,3,5 > $S/f$t.log 2>&1; echo "$t rc=$?"; done
for t in A B C D; do $B -b --python scripts/blender/validate_meshes.py -- $t 2>&1 | grep VALIDATION; done
echo ALLDONE
