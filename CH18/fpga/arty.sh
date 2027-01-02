#!/bin/bash
# Complete Vivado build for the Arty A7-100T, on Windows (Git Bash) from PR-02. Vivado must be on PATH. Work folder: build/arty
B=build/arty; rm -rf build/arty; mkdir -p $B; export PYTHONDONTWRITEBYTECODE=1
python CH18/fpga/sources.py arty | tr -d '\r' > $B/sources.txt || exit 1
vivado.bat -mode batch -nojournal -notrace -log $B/vivado.log -source CH18/fpga/arty_a7_100t.tcl > /dev/null 2>&1
rm -rf .Xil clockInfo.txt dfx_runtime.txt   # left by Vivado
grep -q "^ARTY BUILD DONE" $B/vivado.log && [ -s $B/arty_a7_100t_top.bit ] && echo "ARTY BUILD PASS" || { grep "^ERROR" $B/vivado.log | head; echo "ARTY BUILD FAIL"; exit 1; }
