module edurv32_mc_state_sva (input logic clk_i, rst_ni, ir_we_i, operand_we_i, exec_we_i, mdr_we_i, instr_valid_q, cond_q, input logic [31:0] instr_q, instr_pc_q, a_q, b_q, imm_q, exec_q, mdr_q);
  default disable iff (!rst_ni);
  a_hold_instr:    assert property (@(posedge clk_i) !ir_we_i |=> $stable(instr_q) && $stable(instr_pc_q));
  a_hold_operands: assert property (@(posedge clk_i) !operand_we_i |=> $stable(a_q) && $stable(b_q) && $stable(imm_q));
  a_hold_exec:     assert property (@(posedge clk_i) !exec_we_i |=> $stable(exec_q) && $stable(cond_q));
  a_hold_mdr:      assert property (@(posedge clk_i) !mdr_we_i |=> $stable(mdr_q));
  a_valid:         assert property (@(posedge clk_i) ir_we_i |=> instr_valid_q);
endmodule
bind edurv32_mc_state edurv32_mc_state_sva u_sva (.*);
