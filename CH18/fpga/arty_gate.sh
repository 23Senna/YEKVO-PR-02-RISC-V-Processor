#!/bin/bash
# The placed and routed Arty netlist as a terminal sees it: same testbench as for the RTL, cell models of Vivado, simulator xsim. Windows (Git Bash), from PR-02, after arty.sh.
R=$(pwd -W); W=build/arty/sim; rm -rf build/arty/sim; mkdir -p $W/vec; cp evidence/CH18/vectors/message.txt $W/vec/; G=$(cygpath -m "$(dirname "$(which vivado)")/../data/verilog/src/glbl.v"); cd $W
xvlog.bat -nolog "$R/build/arty/arty_routed.v" "$G" > build.log 2>&1 && xvlog.bat -nolog -sv -d GATE -i "$R/common/tb" "$R/CH18/tb/tb_board.sv" >> build.log 2>&1 && xelab.bat -nolog -timescale 1ns/1ps -L unisims_ver tb_arty glbl -s s >> build.log 2>&1 || { grep "^ERROR" build.log | head -5; exit 1; }
xsim.bat s -nolog -R 2>&1 | tr -d '\r' > run.log; grep "terminal\|RESULT\|MISMATCH" run.log | sed "s/^/arty routed netlist: /" | tee "$R/evidence/CH18/fpga/gate_arty_routed.log"; grep -q "RESULT PASS" run.log
