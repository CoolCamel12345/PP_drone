#!/bin/zsh
# usage: validate.sh B
D="$(cd "$(dirname $0)" && pwd)"
PPD_CONCEPT="$1" PPD_SCRIPT="$D/validate_concept.py" /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd "$D/_runner.py" 2>&1 | grep -v -i "occt\|WorkSession\|Step File\|^$\|\*\*\*\|Statistics\|Transfer\|\[0m\|^FreeCAD 26\|^(C) 20\|LGPL"
