module edurv32_single_cycle_datapath_sva (input logic clk_i, illegal_o, rf_write);
  a_no_commit: assert property (@(posedge clk_i) illegal_o |-> !rf_write);
endmodule
bind edurv32_single_cycle_datapath edurv32_single_cycle_datapath_sva u_sva (.*);
