module and_gate_model_tb;
  `include "tb_common.svh"
  logic a, b, y, e; int fd, n = 0;
  and_gate dut (.a_i(a), .b_i(b), .y_o(y));
  initial begin
    fd = $fopen("vec/and.txt", "r");
    while ($fscanf(fd, "%b %b %b", a, b, e) == 3) begin #1; chk(64'(y), 64'(e), $sformatf("a=%b b=%b y", a, b)); n++; end
    chk(64'(n), 64'd4, "number of vectors read");
    finish_test();
  end
endmodule
