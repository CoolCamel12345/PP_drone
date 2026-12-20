#!/bin/bash
# Builds all four concepts, runs checks, saves .blend/STL, renders 5 views each at 1920x1080 (Cycles, Metal GPU).
cd "$(dirname "$0")/../.."
for t in A B C D; do
  /Applications/Blender.app/Contents/MacOS/Blender -b --python scripts/blender/run_concept.py -- $t > "/private/tmp/claude-501/s/211838393208/scratchpad/final_$t.log" 2>&1
  echo "$t done rc=$?"
done
