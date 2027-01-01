module edurv32_mc_controller_sva (input logic clk_i, rst_ni, is_memory_i, early_unhandled_i, mem_complete_i, ir_we_o, operand_we_o, exec_we_o, mem_phase_o, mdr_we_o, commit_o, invalid_state_o, input logic [2:0] phase_o);
  default disable iff (!rst_ni);
  a_fetch:         assert property (@(posedge clk_i) phase_o == 0 |=> phase_o == 1);
  a_decode_early:  assert property (@(posedge clk_i) phase_o == 1 && early_unhandled_i |=> phase_o == 4);
  a_decode:        assert property (@(posedge clk_i) phase_o == 1 && !early_unhandled_i |=> phase_o == 2);
  a_visit_memory:  assert property (@(posedge clk_i) phase_o == 2 && is_memory_i |=> phase_o == 3);
  a_skip_memory:   assert property (@(posedge clk_i) phase_o == 2 && !is_memory_i |=> phase_o == 4);
  a_memory_wait:   assert property (@(posedge clk_i) phase_o == 3 && !mem_complete_i |=> phase_o == 3);
  a_memory_done:   assert property (@(posedge clk_i) phase_o == 3 && mem_complete_i |=> phase_o == 4);
  a_commit_fetch:  assert property (@(posedge clk_i) phase_o == 4 |=> phase_o == 0);
  a_one_owner:     assert property (@(posedge clk_i) $onehot({ir_we_o, operand_we_o, exec_we_o, mem_phase_o, commit_o, invalid_state_o}));
  a_mdr_owner:     assert property (@(posedge clk_i) mdr_we_o |-> mem_phase_o);
  a_reset:         assert property (@(posedge clk_i) disable iff (1'b0) !rst_ni |-> phase_o == 0);
endmodule
bind edurv32_mc_controller edurv32_mc_controller_sva u_sva (.*);
