#!/bin/bash
# Run one clean test with waveform output and capture it in GTKWave.
# Usage: clean_wave.sh CHxx TOP OUT.png signals t0:t1 file.sv ...   (PLUS="+NAME=value" is passed to the simulation)
c=$1; top=$2; out=$PWD/$3; sig=$4; win=$5; shift 5; root=$PWD; d=$(mktemp -d); { echo "+timescale+1ns/1ps"; for f in "$@"; do echo "$root/$f"; done; } > $d/f
ln -s $root/evidence/$c/vectors $d/vec; cp common/tb/tb_common.svh $d; cd $d; iverilog -g2012 -I. -s $top -c f -o s 2>/dev/null && vvp s +VCD $PLUS | grep RESULT; e=$(grep '^#' $d/wave.vcd | tail -1); echo "#$(( ${e#?} + 40000 ))" >> $d/wave.vcd # empty time at the end, or GTKWave cannot show the last step
python3 $root/common/scripts/shot.py wave $out $d/wave.vcd $sig $win; rm -rf $d
