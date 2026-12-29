module edurv32_compare (
  input  logic [31:0] a_i,
  input  logic [31:0] b_i,
  output logic        eq_o,
  output logic        ltu_o,
  output logic        lt_o
);
  assign eq_o  = (a_i == b_i);
  assign ltu_o = (a_i < b_i);
  assign lt_o  = ($signed(a_i) < $signed(b_i));
endmodule
