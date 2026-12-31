module edurv32_mem_core_sva (input logic clk_i, rst_ni, run_i, supported_o, deferred_o, illegal_o, access_misaligned_o, is_load, is_store, mem_supported, ch9_deferred, ch9_supported, rf_we, mem_read_o, mem_write_o, rf_commit_o,
  input logic [1:0] wb_sel, input logic [3:0] mem_wstrb_o, input logic [31:0] pc_o, alu_result_o, rs1_data_o, imm_o);
  a_address:     assert property (@(posedge clk_i) mem_supported |-> alu_result_o == rs1_data_o + imm_o);
  a_status:      assert property (@(posedge clk_i) $onehot({supported_o, deferred_o, illegal_o, access_misaligned_o}));
  a_blocked:     assert property (@(posedge clk_i) access_misaligned_o || !run_i |-> !mem_read_o && !mem_write_o && !rf_commit_o && mem_wstrb_o == 0);
  a_x0_read:     assert property (@(posedge clk_i) run_i && is_load && mem_supported && !access_misaligned_o |-> mem_read_o);
  a_store_no_rd: assert property (@(posedge clk_i) is_store |-> !rf_commit_o);
  a_code3:       assert property (@(posedge clk_i) wb_sel != 2'd3);
  a_ch9:         assert property (@(posedge clk_i) is_load || is_store |-> ch9_deferred && !ch9_supported && !rf_we);
  a_stop:        assert property (@(posedge clk_i) disable iff (!rst_ni) !supported_o |=> pc_o == $past(pc_o));
endmodule
bind edurv32_mem_core edurv32_mem_core_sva u_sva (.*);
