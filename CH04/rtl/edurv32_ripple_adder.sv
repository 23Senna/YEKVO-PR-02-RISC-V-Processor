module edurv32_ripple_adder #(
  parameter int unsigned WIDTH = 4
) (
  input  logic [WIDTH-1:0] a_i,
  input  logic [WIDTH-1:0] b_i,
  input  logic             carry_i,
  output logic [WIDTH-1:0] sum_o,
  output logic             carry_o
);
  logic [WIDTH:0] carry;
  assign carry[0] = carry_i;
  for (genvar i = 0; i < WIDTH; i++) begin : g_bit
    edurv32_full_adder u_fa (.a_i(a_i[i]), .b_i(b_i[i]), .carry_i(carry[i]), .sum_o(sum_o[i]), .carry_o(carry[i+1]));
  end
  assign carry_o = carry[WIDTH];
endmodule
