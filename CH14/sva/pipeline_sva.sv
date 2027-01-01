module edurv32_pipeline_core_sva (input logic clk_i, rst_ni, fetch_valid_i, dmem_read_o, dmem_write_o, commit_valid_o, commit_rd_we_o, supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o, if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid, rf_we, redirect,
  input logic [3:0] dmem_wstrb_o, input logic [31:0] pc, imem_addr_o, input edurv32_pipe_pkg::if_id_t if_id_q, input edurv32_pipe_pkg::id_ex_t id_ex_q, input edurv32_pipe_pkg::ex_mem_t ex_mem_q, input edurv32_pipe_pkg::mem_wb_t mem_wb_q);
  default disable iff (!rst_ni);
  logic [4:0] st; assign st = {supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o};
  // identity: PC, instruction and rd move together, one stage per cycle
  a_move_valid:  assert property (@(posedge clk_i) 1'b1 |=> {if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid} == $past({fetch_valid_i, if_id_valid, id_ex_valid, ex_mem_valid}));
  a_move_pc:     assert property (@(posedge clk_i) 1'b1 |=> {if_id_q.pc, id_ex_q.pc, ex_mem_q.pc, mem_wb_q.pc} == $past({pc, if_id_q.pc, id_ex_q.pc, ex_mem_q.pc}));
  a_move_instr:  assert property (@(posedge clk_i) 1'b1 |=> {id_ex_q.instr, ex_mem_q.instr, mem_wb_q.instr} == $past({if_id_q.instr, id_ex_q.instr, ex_mem_q.instr}));
  a_rd_owner:    assert property (@(posedge clk_i) (!id_ex_valid || id_ex_q.rd == id_ex_q.instr[11:7]) && (!ex_mem_valid || ex_mem_q.rd == ex_mem_q.instr[11:7]) && (!mem_wb_valid || mem_wb_q.rd == mem_wb_q.instr[11:7]));
  // authority
  a_invalid_no_rf_write:  assert property (@(posedge clk_i) !mem_wb_valid |-> !rf_we && !commit_rd_we_o && !commit_valid_o);
  a_invalid_no_mem_write: assert property (@(posedge clk_i) !mem_wb_valid |-> !dmem_write_o && dmem_wstrb_o == 0);
  a_read_in_mem:          assert property (@(posedge clk_i) dmem_read_o |-> ex_mem_valid && ex_mem_q.is_load);
  a_status:               assert property (@(posedge clk_i) mem_wb_valid ? $onehot(st) : st == 0);
  a_unhandled:            assert property (@(posedge clk_i) mem_wb_valid && !supported_o |-> !rf_we && !dmem_write_o && !commit_valid_o);
  a_store_no_rf:          assert property (@(posedge clk_i) dmem_write_o |-> !rf_we);
  a_x0:                   assert property (@(posedge clk_i) mem_wb_q.rd == 0 |-> !rf_we);
  // PC
  a_fetch:       assert property (@(posedge clk_i) imem_addr_o == pc);
  a_redirect:    assert property (@(posedge clk_i) redirect |=> pc == $past(mem_wb_q.next_pc));
  a_next_fetch:  assert property (@(posedge clk_i) !redirect |=> pc == $past(fetch_valid_i ? pc + 4 : pc));
  a_reset_no_commit: assert property (@(posedge clk_i) disable iff (1'b0) !rst_ni |-> !rf_we && !dmem_write_o && !dmem_read_o && {if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid} == 0);
endmodule
bind edurv32_pipeline_core edurv32_pipeline_core_sva u_sva (.*);
