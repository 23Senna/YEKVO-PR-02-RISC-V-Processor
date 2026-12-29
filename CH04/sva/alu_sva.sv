module edurv32_alu_sva (input logic [31:0] result_o, input logic [3:0] operation_i, input logic zero_o, negative_o, carry_o, overflow_o, illegal_o);
  always_comb begin
    a_zero:       assert final (zero_o == (result_o == 32'b0));
    a_negative:   assert final (negative_o == result_o[31]);
    a_illegal:    assert final (illegal_o == (operation_i >= 4'hA));
    a_safe:       assert final (operation_i < 4'hA || (result_o == 32'b0 && !carry_o && !overflow_o));
    a_nonarith:   assert final (operation_i < 4'h2 || (!carry_o && !overflow_o));
    a_compare01:  assert final (!(operation_i inside {4'h8, 4'h9}) || result_o[31:1] == '0);
  end
endmodule
bind edurv32_alu edurv32_alu_sva u_sva (.*);
