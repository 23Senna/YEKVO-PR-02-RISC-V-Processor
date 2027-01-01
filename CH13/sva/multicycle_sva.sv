module edurv32_multicycle_core_sva (input logic clk_i, rst_ni, mem_read_o, mem_write_o, supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o, commit_valid_o, commit_rd_we_o, rf_we, pc_we, accept, mem_is_load, mem_is_store, cond_q, instr_valid_q,
  input logic [1:0] ctl_wb_sel, input logic [2:0] phase_o, input logic [3:0] mem_wstrb_o, input logic [4:0] rd, input logic [31:0] imem_addr_o, pc, instr_q, instr_pc_q, exec_q, a_q, imm_q);
  default disable iff (!rst_ni);
  logic [4:0] st; assign st = {supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o};
  a_no_early_effect: assert property (@(posedge clk_i) phase_o != 4 |-> !rf_we && !mem_write_o && !pc_we && !commit_rd_we_o && mem_wstrb_o == 0);
  a_pc_hold:         assert property (@(posedge clk_i) phase_o != 4 |=> $stable(pc));
  a_instr_hold:      assert property (@(posedge clk_i) phase_o inside {1, 2, 3} |=> $stable(instr_q) && $stable(instr_pc_q));
  a_instr_pc:        assert property (@(posedge clk_i) phase_o != 0 |-> instr_valid_q && instr_pc_q == pc);
  a_status:          assert property (@(posedge clk_i) phase_o == 4 ? $onehot(st) : st == 0);
  a_unhandled:       assert property (@(posedge clk_i) phase_o == 4 && !supported_o |-> !rf_we && !mem_write_o && !pc_we);
  a_unhandled_pc:    assert property (@(posedge clk_i) phase_o == 4 && !supported_o |=> $stable(pc));
  a_next_pc:         assert property (@(posedge clk_i) pc_we |=> pc == $past(cond_q ? exec_q : instr_pc_q + 4));
  a_read_phase:      assert property (@(posedge clk_i) mem_read_o |-> phase_o == 3);
  a_load_reads:      assert property (@(posedge clk_i) phase_o == 3 && mem_is_load && accept |-> mem_read_o);
  a_address:         assert property (@(posedge clk_i) phase_o == 3 |-> exec_q == a_q + imm_q);
  a_store_no_rf:     assert property (@(posedge clk_i) mem_is_store |-> !rf_we);
  a_x0:              assert property (@(posedge clk_i) rd == 0 |-> !commit_rd_we_o);
  a_code3:           assert property (@(posedge clk_i) ctl_wb_sel != 2'd3);
  a_fetch:           assert property (@(posedge clk_i) imem_addr_o == pc);
  a_reset:           assert property (@(posedge clk_i) disable iff (1'b0) !rst_ni |-> pc == 0 && !commit_valid_o && !mem_write_o && !instr_valid_q);
endmodule
bind edurv32_multicycle_core edurv32_multicycle_core_sva u_sva (.*);
