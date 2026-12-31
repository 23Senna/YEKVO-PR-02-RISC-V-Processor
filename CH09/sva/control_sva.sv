module edurv32_control_unit_sva (input logic [6:0] opcode_i, input logic [2:0] funct3_i, input logic alu_dec_valid_i, alu_dec_illegal_i, alu_b_sel_o, rf_we_o, is_branch_o, is_jal_o, is_jalr_o, supported_o, deferred_o, illegal_o,
  input logic [1:0] alu_a_sel_o, wb_sel_o, input logic [2:0] imm_kind_o);
  always_comb begin
    a_one_status: assert final ($onehot({supported_o, deferred_o, illegal_o}));
    a_safe:       assert final (supported_o || !(rf_we_o || is_branch_o || is_jal_o || is_jalr_o));
    a_branch:     assert final (opcode_i != 7'b1100011 || !rf_we_o);
    a_link:       assert final (!(is_jal_o || is_jalr_o) || (wb_sel_o == 2'd1 && rf_we_o));
    a_opimm:      assert final (!(opcode_i == 7'b0010011 && supported_o) || alu_b_sel_o);
    a_deferred:   assert final (!(opcode_i inside {7'b0000011, 7'b0100011, 7'b0001111, 7'b1110011}) || (deferred_o && !illegal_o));
    a_arith:      assert final (!(opcode_i inside {7'b0110011, 7'b0010011}) || supported_o == (alu_dec_valid_i && !alu_dec_illegal_i));
    a_jalr:       assert final (!(opcode_i == 7'b1100111 && funct3_i != 3'b000) || illegal_o);
    a_branch_f3:  assert final (!(opcode_i == 7'b1100011 && funct3_i[2:1] == 2'b01) || illegal_o);
    a_codes:      assert final (alu_a_sel_o < 2'd2 && wb_sel_o < 2'd3 && imm_kind_o < 3'd5);
  end
endmodule
bind edurv32_control_unit edurv32_control_unit_sva u_sva (.*);
