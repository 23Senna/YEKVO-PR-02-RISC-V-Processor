module edurv32_controlled_slice_sva (input logic clk_i, rst_ni, commit_i, illegal_o, target_misaligned_o, rf_commit_o, input logic [1:0] wb_sel_i, input logic [31:0] pc_o, link_o, wb_data_o);
  a_all_or_none: assert property (@(posedge clk_i) !commit_i || illegal_o || target_misaligned_o |-> !rf_commit_o);
  a_pc_hold:     assert property (@(posedge clk_i) disable iff (!rst_ni) !commit_i || illegal_o || target_misaligned_o |=> pc_o == $past(pc_o));
  a_link_same:   assert property (@(posedge clk_i) wb_sel_i == 2'd1 |-> wb_data_o == link_o);
endmodule
bind edurv32_controlled_slice edurv32_controlled_slice_sva u_sva (.*);
