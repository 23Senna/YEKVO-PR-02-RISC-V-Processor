module tb_ripple_adder;
  `include "tb_common.svh"
  logic [7:0] a, b, s8; logic [3:0] s4; logic c, co4, co8;
  edurv32_ripple_adder #(.WIDTH(4)) dut4 (.a_i(a[3:0]), .b_i(b[3:0]), .carry_i(c), .sum_o(s4), .carry_o(co4));
  edurv32_ripple_adder #(.WIDTH(8)) dut8 (.a_i(a), .b_i(b), .carry_i(c), .sum_o(s8), .carry_o(co8));
  initial begin
    for (int k = 0; k < 2; k++) for (int x = 0; x < 256; x++) for (int y = 0; y < 256; y++) begin
      a = x[7:0]; b = y[7:0]; c = k[0]; #1;
      if (x < 16 && y < 16) chk(64'({co4, s4}), 64'(x + y + k), $sformatf("4-bit a=%0d b=%0d carry=%0d {carry,sum}", x, y, k));
      chk(64'({co8, s8}), 64'(x + y + k), $sformatf("8-bit a=%0d b=%0d carry=%0d {carry,sum}", x, y, k));
    end
    finish_test();
  end
endmodule
