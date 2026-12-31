module edurv32_nonmem_core_sva (input logic clk_i, rst_ni, run_i, supported_o, rf_commit_o, slice_illegal, input logic [31:0] pc_o);
  a_stop:              assert property (@(posedge clk_i) disable iff (!rst_ni) !supported_o |=> pc_o == $past(pc_o));
  a_no_write:          assert property (@(posedge clk_i) !supported_o || !run_i |-> !rf_commit_o);
  a_no_second_illegal: assert property (@(posedge clk_i) supported_o |-> !slice_illegal);
endmodule
bind edurv32_nonmem_core edurv32_nonmem_core_sva u_sva (.*);
