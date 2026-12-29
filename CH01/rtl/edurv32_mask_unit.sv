module edurv32_mask_unit (
  input  logic [31:0] a_i,
  input  logic [31:0] b_i,
  input  logic [1:0]  op_i,
  output logic [31:0] result_o
);
  always_comb begin
    unique case (op_i)
      2'b00: result_o = a_i & b_i;
      2'b01: result_o = a_i | b_i;
      2'b10: result_o = a_i ^ b_i;
      2'b11: result_o = ~a_i;
    endcase
  end
endmodule
