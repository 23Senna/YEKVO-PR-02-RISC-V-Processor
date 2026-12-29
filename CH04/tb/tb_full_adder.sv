module tb_full_adder;
  `include "tb_common.svh"
  logic a, b, c, s, co; int n;
  edurv32_full_adder dut (.a_i(a), .b_i(b), .carry_i(c), .sum_o(s), .carry_o(co));
  initial begin
    for (int v = 0; v < 8; v++) begin
      {a, b, c} = v[2:0]; n = v / 4 + (v / 2) % 2 + v % 2; #1;
      chk(64'({co, s}), 64'(n), $sformatf("a=%0b b=%0b carry=%0b {carry,sum}", a, b, c));
    end
    finish_test();
  end
endmodule
