module edurv32_imm_sva (input logic [31:0] instruction_i, imm_o, input logic [2:0] imm_kind_i, input logic illegal_kind_o);
  always_comb begin
    a_aligned: assert final (!(imm_kind_i inside {3'd2, 3'd4}) || !imm_o[0]);
    a_sign:    assert final (!(imm_kind_i inside {3'd0, 3'd1, 3'd2, 3'd4}) || imm_o[31] == instruction_i[31]);
    a_safe:    assert final (!illegal_kind_o || imm_o == 32'b0);
  end
endmodule
bind edurv32_imm_gen edurv32_imm_sva u_sva (.*);
