# Vivado build of the Arty A7-100T top: synthesis, place, route, timing, bitstream. Called by arty.sh from PR-02, which writes build/arty/sources.txt first.
set out build/arty; set f [open $out/sources.txt]; set src [split [string trim [read $f]] "\n"]; close $f
set_param general.maxThreads 4
foreach s $src { read_verilog -sv $s }
read_mem CH18/sw/boot.hex
read_xdc CH18/fpga/arty_a7_100t.xdc
synth_design -top arty_a7_100t_top -part xc7a100tcsg324-1
opt_design; place_design; route_design
report_route_status -file $out/route.rpt
report_timing_summary -delay_type min_max -report_unconstrained -max_paths 1 -file $out/timing.rpt
report_utilization -file $out/utilization.rpt
report_drc -file $out/drc.rpt
report_methodology -file $out/methodology.rpt
report_clocks -file $out/clocks.rpt
write_verilog -force -mode funcsim $out/arty_routed.v
write_bitstream -force $out/arty_a7_100t_top.bit
puts "ARTY BUILD DONE"
