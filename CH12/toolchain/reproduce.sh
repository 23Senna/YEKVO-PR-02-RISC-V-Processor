#!/bin/bash
# SYS12-003, host side: clone the committed files into a new container, run the Chapter 11 regression there and compare it with the recorded result.
# Usage: bash CH12/toolchain/reproduce.sh      (Docker must be running)
export MSYS_NO_PATHCONV=1; src=$(pwd -W 2>/dev/null || pwd); out=evidence/CH12/reproducibility.log
docker run --rm -v "$src:/src:ro" -v "$src/evidence/CH12:/out" hpretl/iic-osic-tools:2026.12 --skip bash -c '
git config --global --add safe.directory "*"; git clone -q /src /tmp/pr02 && cd /tmp/pr02 || exit 1
echo "host $(hostname), revision $(git rev-parse --short HEAD), clean checkout: $([ -z "$(git status --porcelain)" ] && echo yes || echo no)"
mkdir /tmp/rec && cp evidence/CH11/*.csv evidence/CH11/source_hashes.txt /tmp/rec && rm -rf evidence/CH11
echo "$ python3 common/scripts/run.py CH11"; python3 common/scripts/run.py CH11; rc=$?
iverilog -V 2>/dev/null | head -1; verilator --version; yosys -V
echo "$ python3 CH12/toolchain/compare_runs.py recorded evidence/CH11"; python3 CH12/toolchain/compare_runs.py /tmp/rec evidence/CH11 /out/reproducibility.csv || rc=1
echo "deliberate defect: one cell count changed in the recorded table (expected FAIL), then repaired"; cp /tmp/rec/results.csv /tmp/r; sed -i "s/6284 cells/6285 cells/" /tmp/rec/results.csv
python3 CH12/toolchain/compare_runs.py /tmp/rec evidence/CH11 && rc=1; cp /tmp/r /tmp/rec/results.csv; python3 CH12/toolchain/compare_runs.py /tmp/rec evidence/CH11 || rc=1
echo "exit code $rc"; exit $rc' 2>&1 | sed -n "/^host /,\$p" | tee $out; exit ${PIPESTATUS[0]}
