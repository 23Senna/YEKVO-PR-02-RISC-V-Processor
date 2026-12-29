module tb_ch01_width_review;
  `include "tb_common.svh"
  logic [7:0] a_i, b_i, avg_o; logic [8:0] sum_o; logic [31:0] sext_o; logic lt_signed_o, next_zero_o; int sa, sb;
  ch01_width_review dut (.*);
  initial begin // all 65,536 input pairs, expected values from plain integer arithmetic
    for (int a = 0; a < 256; a++) for (int b = 0; b < 256; b++) begin
      a_i = a[7:0]; b_i = b[7:0]; sa = a > 127 ? a - 256 : a; sb = b > 127 ? b - 256 : b; #1;
      chk(64'(sum_o), 64'(a + b), $sformatf("case1 sum a=%0d b=%0d", a, b));
      chk(64'(sext_o), {32'd0, sa}, $sformatf("case2 sign extension a=%0d", a));
      chk(64'(lt_signed_o), 64'(sa < sb ? 1 : 0), $sformatf("case3 signed less-than a=%0d b=%0d", sa, sb));
      chk(64'(next_zero_o), 64'(a == 255 ? 1 : 0), $sformatf("case4 next is zero a=%0d", a));
      chk(64'(avg_o), 64'((a + b) / 2), $sformatf("case5 average a=%0d b=%0d", a, b));
    end
    finish_test();
  end
endmodule
