#!/bin/bash
# Full evidence run for one chapter: regression (captured in a terminal) and notebooks in parallel, then waveforms.
# Usage: bash common/scripts/chapter.sh CH01
c=$1; mkdir -p evidence/$c/captures; o=$(mktemp)
python3 common/scripts/shot.py term evidence/$c/captures/regression.png "python3 common/scripts/run.py $c 2>&1 | tee $o" & a=$!
python3 common/scripts/nb.py $c & b=$!
wait $a; wait $b; n=$?; cat $o; grep -q 'OVERALL PASS' $o || exit 1
python3 common/scripts/waves.py $c; exit $n
