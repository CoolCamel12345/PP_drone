#!/bin/zsh
D="$(cd "$(dirname $0)" && pwd)"
$D/fc.sh $D/build_assembly.py | grep -v "^MbD\|^Time\|Convergence\|hasher"
$D/fc.sh $D/finalize_assembly.py | grep -v "^MbD\|^Time\|Convergence\|hasher"
