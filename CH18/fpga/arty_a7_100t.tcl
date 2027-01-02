# Vivado build of the Arty A7-100T top. Usage from PR-02: vivado -mode batch -source CH18/fpga/arty_a7_100t.tcl
# Prepared, but not run: Vivado is not installed here.
set out build/arty; file mkdir $out
foreach f [split [exec python3 CH18/fpga/sources.py arty] "\n"] { read_verilog -sv $f }
read_xdc CH18/fpga/arty_a7_100t.xdc
synth_design -top arty_a7_100t_top -part xc7a100tcsg324-1 -generic ROM_FILE=[file normalize CH18/sw/boot.hex]
report_utilization -file $out/utilization_synth.rpt
opt_design; place_design; route_design
report_timing_summary -file $out/timing.rpt
report_utilization -file $out/utilization.rpt
report_drc -file $out/drc.rpt
write_bitstream -force $out/arty_a7_100t_top.bit
