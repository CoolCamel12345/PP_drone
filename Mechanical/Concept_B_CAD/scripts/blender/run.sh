#!/bin/zsh
D="$(cd "$(dirname $0)" && pwd)"
/Applications/Blender.app/Contents/MacOS/Blender -b --python "$D/render_cb.py" -- "$@" 2>&1 | grep -E "rendered|saved|Error|Traceback|File|error" | head -40
