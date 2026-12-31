module edurv32_cf_slice_sva (input logic clk_i, rst_ni, commit_i, illegal_o, target_misaligned_o, input logic [31:0] pc_o);
  a_hold: assert property (@(posedge clk_i) disable iff (!rst_ni) !commit_i || illegal_o || target_misaligned_o |=> pc_o == $past(pc_o));
endmodule
bind edurv32_cf_slice edurv32_cf_slice_sva u_sva (.*);
