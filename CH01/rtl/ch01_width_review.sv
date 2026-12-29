// RTL01-003: corrected versions of five width/signedness fragments.
module ch01_width_review (
  input  logic [7:0]  a_i,
  input  logic [7:0]  b_i,
  output logic [8:0]  sum_o,       // case 1: keep the ninth bit
  output logic [31:0] sext_o,      // case 2: extend a signed byte
  output logic        lt_signed_o, // case 3: signed comparison
  output logic        next_zero_o, // case 4: 8-bit counter will wrap to zero
  output logic [7:0]  avg_o        // case 5: average, needs a 9-bit intermediate
);
  assign sum_o       = {1'b0, a_i} + {1'b0, b_i};
  assign sext_o      = {{24{a_i[7]}}, a_i};
  assign lt_signed_o = $signed(a_i) < $signed(b_i);
  assign next_zero_o = (a_i + 8'd1) == 8'd0;
  assign avg_o       = 8'(({1'b0, a_i} + {1'b0, b_i}) >> 1);
endmodule
