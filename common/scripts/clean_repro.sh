#!/bin/bash
# Independent reproduction: clone only the committed files into a new temporary directory and follow the README.
# Usage (host): docker run --rm -v "<PR-02>:/src:ro" hpretl/iic-osic-tools:2026.12 --skip bash /src/common/scripts/clean_repro.sh CH00 ...
git config --global --add safe.directory '*'
d=$(mktemp -d); git clone -q /src $d/pr02 && cd $d/pr02 || exit 1
echo "host $(hostname), revision $(git rev-parse --short HEAD), directory $PWD"
[ -z "$(git status --porcelain)" ] && echo "clean checkout: yes"
python3 common/scripts/run.py "$@"; rc=$?
[ -n "$NB" ] && { python3 common/scripts/nb.py $NB || rc=1; }
echo "reproduction exit code $rc"; exit $rc
