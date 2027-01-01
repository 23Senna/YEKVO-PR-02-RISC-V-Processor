module edurv32_singlecycle_core_sva (input logic clk_i, rst_ni, mem_read_o, mem_write_o, supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o, commit_valid_o, commit_rd_we_o, mem_is_load, mem_is_store, mem_supported,
  input logic [1:0] ctl_wb_sel, input logic [3:0] mem_wstrb_o, input logic [4:0] commit_rd_addr_o, input logic [31:0] imem_addr_o, commit_pc_o, commit_insn_o, imem_rdata_i, pc, next_pc_raw, alu_result, rs1_data, imm);
  default disable iff (!rst_ni);
  a_status_onehot:      assert property (@(posedge clk_i) $onehot({supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o}));
  a_supported_commits:  assert property (@(posedge clk_i) supported_o == commit_valid_o);
  a_no_bad_rf_commit:   assert property (@(posedge clk_i) deferred_o || illegal_o || access_misaligned_o || target_misaligned_o |-> !commit_rd_we_o);
  a_no_bad_memory:      assert property (@(posedge clk_i) !supported_o |-> !mem_read_o && !mem_write_o && mem_wstrb_o == 0);
  a_hold_pc:            assert property (@(posedge clk_i) !supported_o |=> pc == $past(pc));
  a_next_pc:            assert property (@(posedge clk_i) supported_o |=> pc == $past(next_pc_raw));
  a_store_no_rf_commit: assert property (@(posedge clk_i) mem_write_o |-> !commit_rd_we_o);
  a_load_x0:            assert property (@(posedge clk_i) mem_read_o && commit_rd_addr_o == 0 |-> !commit_rd_we_o);
  a_load_reads:         assert property (@(posedge clk_i) supported_o && mem_is_load |-> mem_read_o);
  a_address:            assert property (@(posedge clk_i) mem_supported |-> alu_result == rs1_data + imm);
  a_code3:              assert property (@(posedge clk_i) ctl_wb_sel != 2'd3);
  a_fetch:              assert property (@(posedge clk_i) imem_addr_o == pc && commit_pc_o == pc && commit_insn_o == imem_rdata_i);
  a_reset:              assert property (@(posedge clk_i) disable iff (1'b0) !rst_ni |-> pc == 0 && !commit_valid_o && !mem_write_o);
endmodule
bind edurv32_singlecycle_core edurv32_singlecycle_core_sva u_sva (.*);
