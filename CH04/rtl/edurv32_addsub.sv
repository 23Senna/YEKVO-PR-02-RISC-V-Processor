module edurv32_addsub #(
  parameter int unsigned WIDTH = 32
) (
  input  logic [WIDTH-1:0] a_i,
  input  logic [WIDTH-1:0] b_i,
  input  logic             subtract_i,
  output logic [WIDTH-1:0] result_o,
  output logic             carry_o,
  output logic             overflow_o
);
  logic [WIDTH-1:0] b_eff;
  assign b_eff = b_i ^ {WIDTH{subtract_i}};
  assign {carry_o, result_o} = {1'b0, a_i} + {1'b0, b_eff} + (WIDTH+1)'(subtract_i);
  assign overflow_o = (a_i[WIDTH-1] == b_eff[WIDTH-1]) && (result_o[WIDTH-1] != a_i[WIDTH-1]);
endmodule
