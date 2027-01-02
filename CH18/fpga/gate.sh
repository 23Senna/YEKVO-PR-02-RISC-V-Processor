#!/bin/bash
# The synthesized netlists as a terminal sees them: same testbench as for the RTL, with the cell models of Yosys. Needs build.sh first.
O=evidence/CH18/fpga; Y=$(yosys-config --datdir); W=$(mktemp -d); mkdir -p $W/vec; cp evidence/CH18/vectors/{boot.hex,message.txt} $W/vec/; R=$PWD
g() { iverilog -g2012 -gno-assertions -DGATE -I common/tb -I "$Y/ecp5" -s tb_$1 -o $W/$1 $R/build/ch18/$1_netlist.v $2 CH18/tb/tb_board.sv > $W/$1.build 2>&1 || { head -5 $W/$1.build; exit 1; }; (cd $W && vvp $1) | grep "terminal\|RESULT\|MISMATCH" | sed "s/^/$1 netlist: /" > $O/gate_$1.log; cat $O/gate_$1.log; grep -q "RESULT PASS" $O/gate_$1.log; }
g arty "$Y/xilinx/cells_sim.v" & A=$!; g ulx3s "$Y/ecp5/cells_sim.v $Y/ecp5/cells_bb.v" & U=$!; wait $A; a=$?; wait $U; u=$?; rm -rf "$W"; [ $a = 0 ] && [ $u = 0 ]
