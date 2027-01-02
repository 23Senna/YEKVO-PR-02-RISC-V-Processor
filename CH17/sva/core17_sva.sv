// Integration assertions. They look at connections between blocks: the same instruction on both sides, one priority, no effect without permission.
module edurv32_core17_sva (
  input logic clk_i, rst_ni, if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid, stall, redirect, stop, kill_if, kill_id, kill_ex, taken, permitted, mem_accept, wb_permitted, rf_we, wb_to_rs1, wb_to_rs2, use_rs1, use_rs2, ex_use_rs1, ex_use_rs2,
  input logic dmem_req_o, dmem_we_o, commit_valid_o, commit_rd_we_o, commit_store_o, input logic [3:0] dmem_be_o, commit_mem_be_o, input logic [4:0] commit_status_o, commit_rd_addr_o, rs1, rs2, ex_rs1, ex_rs2, rf_waddr, input logic [1:0] fwd_a, fwd_b,
  input logic [31:0] pc, next_pc, imem_addr_o, imem_rdata_i, dmem_addr_o, dmem_wdata_o, dmem_rdata_i, commit_pc_o, commit_insn_o, commit_next_pc_o, commit_rd_data_o, commit_mem_addr_o, commit_mem_wdata_o, rf_rs1, rf_rs2, rf_wdata, ex_rs1_value, ex_rs2_value, target, redirect_target, redirect_pc,
  input edurv32_pipe_pkg::if_id_t if_id_q, input edurv32_pipe_pkg::id_ex_t id_ex_q, input edurv32_pipe_pkg::ex_mem_t ex_mem_q, input edurv32_pipe_pkg::mem_wb_t mem_wb_q
);
  default disable iff (!rst_ni);
  // one priority for the state owners
  a_state_if_id:   assert property (@(posedge clk_i) 1'b1 |=> if_id_valid == ($past(redirect || stop) ? 1'b0 : $past(stall) ? $past(if_id_valid) : 1'b1));
  a_state_id_ex:   assert property (@(posedge clk_i) 1'b1 |=> id_ex_valid == $past(if_id_valid && !stall && !redirect && !stop));
  a_state_ex_mem:  assert property (@(posedge clk_i) 1'b1 |=> ex_mem_valid == $past(id_ex_valid && !stop));
  a_state_mem_wb:  assert property (@(posedge clk_i) 1'b1 |=> mem_wb_valid == $past(ex_mem_valid));
  a_state_pc:      assert property (@(posedge clk_i) 1'b1 |=> pc == ($past(stop) ? $past(ex_mem_q.pc) : $past(redirect) ? $past(target) : $past(stall) ? $past(pc) : $past(pc) + 32'd4));
  // state transfer: the same instruction on both sides of a register
  a_if_id_pair:    assert property (@(posedge clk_i) !stall || stop |=> if_id_q.pc == $past(imem_addr_o) && if_id_q.instr == $past(imem_rdata_i));
  a_if_id_hold:    assert property (@(posedge clk_i) stall && !stop |=> $stable(if_id_q));
  a_id_ex_same:    assert property (@(posedge clk_i) 1'b1 |=> id_ex_q.pc == $past(if_id_q.pc) && id_ex_q.instr == $past(if_id_q.instr) && id_ex_q.rd == $past(if_id_q.instr[11:7]) && ex_rs1 == $past(if_id_q.instr[19:15]) && ex_rs2 == $past(if_id_q.instr[24:20]) && ex_use_rs1 == $past(use_rs1) && ex_use_rs2 == $past(use_rs2));
  a_ex_mem_same:   assert property (@(posedge clk_i) 1'b1 |=> ex_mem_q.pc == $past(id_ex_q.pc) && ex_mem_q.instr == $past(id_ex_q.instr) && ex_mem_q.rd == $past(id_ex_q.rd) && ex_mem_q.store_data == $past(ex_rs2_value));
  a_mem_wb_same:   assert property (@(posedge clk_i) 1'b1 |=> mem_wb_q.pc == $past(ex_mem_q.pc) && mem_wb_q.instr == $past(ex_mem_q.instr) && mem_wb_q.rd == $past(ex_mem_q.rd));
  // operands: select, metadata and value belong to the same producer and consumer
  a_operand_a:     assert property (@(posedge clk_i) ex_rs1_value == (fwd_a == 2'b10 ? ex_mem_q.result : fwd_a == 2'b01 ? mem_wb_q.data : id_ex_q.rs1_value));
  a_operand_b:     assert property (@(posedge clk_i) ex_rs2_value == (fwd_b == 2'b10 ? ex_mem_q.result : fwd_b == 2'b01 ? mem_wb_q.data : id_ex_q.rs2_value));
  a_producer_a:    assert property (@(posedge clk_i) fwd_a[1] |-> ex_mem_valid && mem_accept && ex_mem_q.rf_write && ex_mem_q.rd == ex_rs1 && ex_rs1 != 5'd0);
  a_producer_b:    assert property (@(posedge clk_i) fwd_b[1] |-> ex_mem_valid && mem_accept && ex_mem_q.rf_write && ex_mem_q.rd == ex_rs2 && ex_rs2 != 5'd0);
  a_wb_to_id:      assert property (@(posedge clk_i) wb_to_rs1 || wb_to_rs2 |-> rf_we);
  // memory boundary
  a_store_owner:   assert property (@(posedge clk_i) dmem_we_o |-> dmem_req_o && ex_mem_valid && mem_accept && ex_mem_q.is_store && dmem_be_o != 4'd0);
  a_load_owner:    assert property (@(posedge clk_i) dmem_req_o && !dmem_we_o |-> ex_mem_valid && mem_accept && ex_mem_q.is_load && dmem_be_o == 4'd0);
  a_request_addr:  assert property (@(posedge clk_i) dmem_req_o |-> dmem_addr_o == {ex_mem_q.result[31:2], 2'b00});
  a_request_idle:  assert property (@(posedge clk_i) !dmem_req_o |-> !dmem_we_o && dmem_be_o == 4'd0 && dmem_addr_o == 32'd0 && dmem_wdata_o == 32'd0);
  a_store_commit:  assert property (@(posedge clk_i) dmem_we_o |=> commit_store_o && commit_mem_addr_o == $past(dmem_addr_o) && commit_mem_wdata_o == $past(dmem_wdata_o) && commit_mem_be_o == $past(dmem_be_o));
  a_commit_store:  assert property (@(posedge clk_i) commit_store_o |-> $past(dmem_we_o));
  a_load_value:    assert property (@(posedge clk_i) dmem_req_o && !dmem_we_o && ex_mem_q.mem_size == 2'd2 |=> mem_wb_q.data == $past(dmem_rdata_i));
  // commit boundary
  a_commit_owner:  assert property (@(posedge clk_i) commit_rd_we_o |-> mem_wb_valid && mem_wb_q.rf_write && mem_wb_q.supported && commit_rd_addr_o == mem_wb_q.rd && commit_rd_data_o == mem_wb_q.data && commit_pc_o == mem_wb_q.pc);
  a_commit_rf:     assert property (@(posedge clk_i) commit_rd_we_o == rf_we && (!rf_we || rf_waddr == commit_rd_addr_o && rf_wdata == commit_rd_data_o));
  a_commit_status: assert property (@(posedge clk_i) $onehot0(commit_status_o) && (commit_status_o != 5'd0) == mem_wb_valid && commit_valid_o == commit_status_o[4]);
  a_x0:            assert property (@(posedge clk_i) commit_rd_we_o |-> commit_rd_addr_o != 5'd0);
  // control boundary
  a_redirect:      assert property (@(posedge clk_i) redirect |-> id_ex_valid && taken && permitted && !stop && redirect_pc == id_ex_q.pc && redirect_target == target);
  a_kill:          assert property (@(posedge clk_i) {kill_ex, kill_id, kill_if} == (stop ? 3'b111 : redirect ? 3'b011 : 3'b000));
  a_stop:          assert property (@(posedge clk_i) stop == (ex_mem_valid && !mem_accept));
  a_fetch:         assert property (@(posedge clk_i) imem_addr_o == pc && pc[1:0] == 2'b00);
  a_next_pc:       assert property (@(posedge clk_i) 1'b1 |=> pc == $past(next_pc));
endmodule
bind edurv32_core edurv32_core17_sva u_core17_sva (.*);
// Reset distribution: every valid bit is 0 and the PC is the start address, without waiting for a clock edge.
module edurv32_core17_reset_sva (input logic clk_i, rst_ni, if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid, rf_we, dmem_req_o, input logic [31:0] pc, input logic [4:0] commit_status_o);
  a_reset_all:     assert property (@(posedge clk_i) !rst_ni |-> !if_id_valid && !id_ex_valid && !ex_mem_valid && !mem_wb_valid && pc == 32'd0 && !rf_we && !dmem_req_o && commit_status_o == 5'd0);
endmodule
bind edurv32_core edurv32_core17_reset_sva u_core17_reset_sva (.*);
