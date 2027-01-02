#!/bin/bash
# FPGA flow in the container, from PR-02: synthesis for the Arty A7-100T (resource report), complete build for the ULX3S (timing and bitstream, built twice), simulation of both synthesized netlists. Results: evidence/CH18/fpga
set -o pipefail; O=evidence/CH18/fpga; B=$(mktemp -d); mkdir -p $O; export PYTHONDONTWRITEBYTECODE=1; R=$PWD; SEED=20270101
python3 CH18/toolchain/make_config.py --check && python3 CH18/toolchain/build_sw.py --check || exit 1
cp CH18/sw/boot.hex $B/                                                   # both tops read boot.hex from the work folder
Y() { (cd $B && yosys -q -l $1.log -p "read_verilog -sv $(cd $R && python3 CH18/fpga/sources.py $1 | sed "s#^#$R/#" | tr '\n' ' '); $3 -top $2; check -assert; tee -o $R/$O/$1_resources.txt stat; write_verilog -noattr $1_netlist.v") || { echo "$1 synthesis FAIL"; tail -5 $B/$1.log; exit 1; }; }
Y arty arty_a7_100t_top "synth_xilinx -family xc7 -flatten" & A=$!
Y ulx3s ulx3s_top "synth_ecp5 -json $B/ulx3s.json" & U=$!
wait $A || exit 1; wait $U || exit 1
pnr() { nextpnr-ecp5 --25k --package CABGA381 --json $B/ulx3s.json --lpf CH18/fpga/ulx3s.lpf --textcfg $B/$1.config --report $B/$1.json --seed $SEED --freq 25 > $B/$1.log 2>&1 && ecppack --compress $B/$1.config $B/$1.bit || { echo "ULX3S place and route FAIL"; tail -5 $B/$1.log; exit 1; }; }
pnr a & P=$!; pnr b & Q=$!; wait $P || exit 1; wait $Q || exit 1
cp $B/a.bit $O/ulx3s_top.bit; cp $B/a.json $O/ulx3s_timing.json; grep -v "^$" $B/a.log | grep -v "Info: .*\(iter\|wirelen\)" | sed "s#$B/##g" > $O/ulx3s_nextpnr.log
mkdir -p build/ch18; cp $B/arty_netlist.v $B/ulx3s_netlist.v build/ch18/     # large, rebuilt when needed, only the hashes are kept
python3 CH18/fpga/report.py $B $O
rm -rf "$B"
