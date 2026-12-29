#!/bin/bash
# RTL02-001: unsupported mux configurations must stop at elaboration.
d=$(mktemp -d); rc=0
for c in "1 32 reject" "17 32 reject" "4 0 reject" "2 1 accept" "16 32 accept"; do set -- $c
  echo "module t; edurv32_mux #(.NUM($1), .WIDTH($2)) u (.data_i(), .sel_i(), .y_o(), .sel_illegal_o()); endmodule" > $d/t.sv
  if iverilog -g2012 -s t -o $d/o CH02/rtl/edurv32_mux.sv $d/t.sv >$d/log 2>&1; then r=accept; else r=reject; fi
  [ $r = $3 ] || rc=1; echo "NUM=$1 WIDTH=$2: $r (expected $3) $(grep -o 'edurv32_mux: NUM.*' $d/log | head -1)"
done; rm -rf $d; exit $rc
