#!/bin/zsh
# usage: fc.sh script.py [env...]   runs a script in headless FreeCAD, filtering OCCT noise
D="$(cd "$(dirname $0)" && pwd)"
PPD_SCRIPT="$1" /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd "$D/_runner.py" 2>&1 | grep -v -i "occt\|WorkSession\|Step File\|^$\|\*\*\*\|Statistics\|Transfer\|\[0m\|^FreeCAD 26\|^(C) 20\|LGPL"
