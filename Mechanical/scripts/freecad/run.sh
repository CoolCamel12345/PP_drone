#!/bin/zsh
# usage: run.sh script.py   (filters OCCT noise)
PPD_SCRIPT="$1" /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd "$(dirname $0)/_runner.py" 2>&1 | grep -v -i "occt\|WorkSession\|Step File\|^$\|\*\*\*\|Statistics\|Transfer\|\[0m\|^FreeCAD 26\|^(C) 20\|LGPL"
