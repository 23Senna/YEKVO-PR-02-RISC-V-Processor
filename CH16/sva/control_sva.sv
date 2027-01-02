module edurv32_control_core_sva (input logic clk_i, rst_ni, fetch_valid_i, dmem_read_o, dmem_write_o, commit_valid_o, commit_rd_we_o, supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o, if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid, rf_we, redirect_o, stop_o, stall_o, store_fwd_o, accept, commit_ok, ex_use_rs1, ex_use_rs2,
  input logic [2:0] kill_o, input logic [1:0] fwd_a_o, fwd_b_o, input logic [3:0] dmem_wstrb_o, input logic [4:0] ex_rs1, ex_rs2, input logic [31:0] pc, imem_addr_o, dmem_raddr_o, dmem_waddr_o, redirect_pc_o, redirect_target_o, input edurv32_pipe_pkg::if_id_t if_id_q, input edurv32_pipe_pkg::id_ex_t id_ex_q, input edurv32_pipe_pkg::ex_mem_t ex_mem_q, input edurv32_pipe_pkg::mem_wb_t mem_wb_q);
  default disable iff (!rst_ni);
  logic [4:0] st; assign st = {supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o};
  function automatic logic young(input logic use_i, input logic [4:0] rs); return use_i && rs != 0 && ex_mem_valid && accept && (ex_mem_q.rf_write || ex_mem_q.is_load) && ex_mem_q.rd == rs; endfunction
  function automatic logic old(input logic use_i, input logic [4:0] rs); return use_i && rs != 0 && mem_wb_valid && commit_ok && mem_wb_q.rf_write && mem_wb_q.rd == rs; endfunction
  // source of each operand
  a_fwd_a_exmem_is_eligible: assert property (@(posedge clk_i) id_ex_valid && fwd_a_o == 2'b10 |-> young(ex_use_rs1, ex_rs1) && !ex_mem_q.is_load);
  a_fwd_b_exmem_is_eligible: assert property (@(posedge clk_i) id_ex_valid && fwd_b_o == 2'b10 |-> young(ex_use_rs2, ex_rs2) && !ex_mem_q.is_load);
  a_fwd_a_memwb_is_youngest: assert property (@(posedge clk_i) id_ex_valid && fwd_a_o == 2'b01 |-> old(ex_use_rs1, ex_rs1) && !young(ex_use_rs1, ex_rs1));
  a_fwd_b_memwb_is_youngest: assert property (@(posedge clk_i) id_ex_valid && fwd_b_o == 2'b01 |-> old(ex_use_rs2, ex_rs2) && !young(ex_use_rs2, ex_rs2));
  a_fwd_a_default:           assert property (@(posedge clk_i) id_ex_valid && fwd_a_o == 2'b00 |-> !young(ex_use_rs1, ex_rs1) && !old(ex_use_rs1, ex_rs1));
  a_fwd_b_default:           assert property (@(posedge clk_i) id_ex_valid && fwd_b_o == 2'b00 |-> !young(ex_use_rs2, ex_rs2) && !old(ex_use_rs2, ex_rs2));
  // stall
  a_stall_cause:             assert property (@(posedge clk_i) stall_o |-> if_id_valid && id_ex_valid && id_ex_q.is_load && id_ex_q.rd != 0 && (id_ex_q.rd == if_id_q.instr[19:15] || id_ex_q.rd == if_id_q.instr[24:20]));
  a_stall_holds_ifid:        assert property (@(posedge clk_i) stall_o && !stop_o |=> $stable(if_id_valid) && $stable(if_id_q) && $stable(pc));
  a_stall_injects_bubble:    assert property (@(posedge clk_i) stall_o |=> !id_ex_valid);
  a_stall_one_cycle:         assert property (@(posedge clk_i) stall_o |=> !stall_o);
  a_store_to_load:           assert property (@(posedge clk_i) store_fwd_o == (dmem_read_o && dmem_write_o && dmem_raddr_o[31:2] == dmem_waddr_o[31:2]));
  // identity: nothing is lost or doubled, except what the owner removes
  a_move_valid:  assert property (@(posedge clk_i) 1'b1 |=> {id_ex_valid, ex_mem_valid, mem_wb_valid} == $past({if_id_valid && !stall_o && !kill_o[1], id_ex_valid && !kill_o[2], ex_mem_valid}));
  a_move_if:     assert property (@(posedge clk_i) !stall_o || kill_o[0] |=> if_id_valid == $past(fetch_valid_i && !kill_o[0]) && if_id_q.pc == $past(pc));
  a_move_pc:     assert property (@(posedge clk_i) 1'b1 |=> {id_ex_q.pc, ex_mem_q.pc, mem_wb_q.pc} == $past({if_id_q.pc, id_ex_q.pc, ex_mem_q.pc}));
  a_move_instr:  assert property (@(posedge clk_i) 1'b1 |=> {id_ex_q.instr, ex_mem_q.instr, mem_wb_q.instr} == $past({if_id_q.instr, id_ex_q.instr, ex_mem_q.instr}));
  a_rd_owner:    assert property (@(posedge clk_i) (!id_ex_valid || id_ex_q.rd == id_ex_q.instr[11:7]) && (!ex_mem_valid || ex_mem_q.rd == ex_mem_q.instr[11:7]) && (!mem_wb_valid || mem_wb_q.rd == mem_wb_q.instr[11:7]));
  // authority, as in Chapter 14
  a_invalid_no_rf_write:  assert property (@(posedge clk_i) !mem_wb_valid |-> !rf_we && !commit_rd_we_o && !commit_valid_o);
  a_invalid_no_mem_write: assert property (@(posedge clk_i) !mem_wb_valid |-> !dmem_write_o && dmem_wstrb_o == 0);
  a_read_in_mem:          assert property (@(posedge clk_i) dmem_read_o |-> ex_mem_valid && ex_mem_q.is_load);
  a_status:               assert property (@(posedge clk_i) mem_wb_valid ? $onehot(st) : st == 0);
  a_unhandled:            assert property (@(posedge clk_i) mem_wb_valid && !supported_o |-> !rf_we && !dmem_write_o && !commit_valid_o);
  a_x0:                   assert property (@(posedge clk_i) mem_wb_q.rd == 0 |-> !rf_we);
  // PC
  a_fetch:       assert property (@(posedge clk_i) imem_addr_o == pc);
  a_redirect_pc: assert property (@(posedge clk_i) redirect_o |=> pc == $past(redirect_target_o));
  a_stop_pc:     assert property (@(posedge clk_i) stop_o |=> pc == $past(ex_mem_q.pc));
  a_next_fetch:  assert property (@(posedge clk_i) !redirect_o && !stop_o |=> pc == $past(fetch_valid_i && !stall_o ? pc + 4 : pc));
  // redirect and removal
  a_redirect_owner:   assert property (@(posedge clk_i) redirect_o |-> id_ex_valid && (id_ex_q.is_branch || id_ex_q.is_jal || id_ex_q.is_jalr) && redirect_pc_o == id_ex_q.pc && redirect_target_o[1:0] == 0);
  a_redirect_or_stop: assert property (@(posedge clk_i) !(redirect_o && stop_o));
  a_redirect_no_stall: assert property (@(posedge clk_i) !(redirect_o && stall_o));             // EX holds either a load or a branch
  a_kill_cause:       assert property (@(posedge clk_i) kill_o == (stop_o ? 3'b111 : redirect_o ? 3'b011 : 3'b000));
  a_kill_if_id:       assert property (@(posedge clk_i) redirect_o || stop_o |=> !if_id_valid && !id_ex_valid);
  a_kill_ex:          assert property (@(posedge clk_i) stop_o |=> !ex_mem_valid);
  a_owner_survives:   assert property (@(posedge clk_i) redirect_o |=> ex_mem_valid && ex_mem_q.pc == $past(redirect_pc_o));
  a_older_survive:    assert property (@(posedge clk_i) ex_mem_valid |=> mem_wb_valid && mem_wb_q.pc == $past(ex_mem_q.pc));
  a_not_taken:        assert property (@(posedge clk_i) id_ex_valid && !redirect_o && !stop_o && !stall_o && if_id_valid |=> id_ex_valid && id_ex_q.pc == $past(if_id_q.pc));
  a_reset_clean: assert property (@(posedge clk_i) disable iff (1'b0) !rst_ni |-> !rf_we && !dmem_write_o && !dmem_read_o && !stall_o && !redirect_o && !stop_o && kill_o == 0 && fwd_a_o == 0 && fwd_b_o == 0 && {if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid} == 0);
endmodule
bind edurv32_control_core edurv32_control_core_sva u_sva (.*);
