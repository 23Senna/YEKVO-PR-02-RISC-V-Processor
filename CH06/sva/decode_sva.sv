module edurv32_decode_sva (input logic [6:0] opcode_i, input logic [3:0] alu_operation_o, input logic operand_b_is_imm_o, valid_o, illegal_o);
  always_comb begin
    a_exclusive: assert final (!(valid_o && illegal_o));
    a_other:     assert final (opcode_i inside {7'b0110011, 7'b0010011} || !(valid_o || illegal_o));
    a_no_subi:   assert final (!(operand_b_is_imm_o && alu_operation_o == 4'h1));
    a_frozen:    assert final (alu_operation_o <= 4'h9);
  end
endmodule
bind edurv32_alu_decode edurv32_decode_sva u_sva (.*);
