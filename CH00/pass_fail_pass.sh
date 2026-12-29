#!/bin/bash
# Book sections 0.5.2 and 0.6 with the book's own commands, on a temporary copy.
d=$(mktemp -d); cp -r "$(dirname "$0")/rtl" "$(dirname "$0")/tb" $d; cd $d
go(){ echo "\$ iverilog -g2012 -o simv rtl/and_gate.sv tb/and_gate_tb.sv && vvp simv"; iverilog -g2012 -o simv rtl/and_gate.sv tb/and_gate_tb.sv && vvp simv; echo "exit code: $?"; echo; }
echo "== 1. Original design"; go; cp rtl/and_gate.sv ok.sv
echo "== 2. Defect injected: & changed to |"; sed -i 's/a_i & b_i/a_i | b_i/' rtl/and_gate.sv; grep assign rtl/and_gate.sv; go
echo "== 3. Repaired"; sed -i 's/a_i | b_i/a_i \& b_i/' rtl/and_gate.sv; cmp ok.sv rtl/and_gate.sv && echo "file identical to original"; grep assign rtl/and_gate.sv; go; rm -rf $d
