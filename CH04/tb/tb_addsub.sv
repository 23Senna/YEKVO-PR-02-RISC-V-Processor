module tb_addsub;
  `include "tb_common.svh"
  logic [31:0] a, b, r, er; logic sub, c, v, ez, en, ec, ev, ei; logic [3:0] op, r4; logic c4, v4; int fd, sx, sy, m, s;
  edurv32_addsub #(.WIDTH(32)) dut (.a_i(a), .b_i(b), .subtract_i(sub), .result_o(r), .carry_o(c), .overflow_o(v));
  edurv32_addsub #(.WIDTH(4)) dut4 (.a_i(a[3:0]), .b_i(b[3:0]), .subtract_i(sub), .result_o(r4), .carry_o(c4), .overflow_o(v4));
  initial begin
    for (int k = 0; k < 2; k++) for (int x = 0; x < 16; x++) for (int y = 0; y < 16; y++) begin // exhaustive four-bit check with integers
      sub = k[0]; a = x; b = y; sx = x > 7 ? x - 16 : x; sy = y > 7 ? y - 16 : y; m = k ? x - y : x + y; s = k ? sx - sy : sx + sy; #1;
      chk(64'({c4, v4, r4}), 64'({k ? (x >= y) : (m > 15), (s > 7) || (s < -8), m[3:0]}), $sformatf("4-bit subtract=%0d a=%0d b=%0d {carry,overflow,result}", k, x, y));
    end
    fd = $fopen("vec/addsub.txt", "r");
    while ($fscanf(fd, "%h %h %h %h %b %b %b %b %b", op, a, b, er, ez, en, ec, ev, ei) == 9) begin
      sub = op[0]; #1 chk(64'({c, v, r}), 64'({ec, ev, er}), $sformatf("subtract=%0d a=%h b=%h {carry,overflow,result}", sub, a, b));
    end
    finish_test();
  end
endmodule
