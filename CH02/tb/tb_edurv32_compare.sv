module tb_edurv32_compare;
  `include "tb_common.svh"
  logic [31:0] a_i, b_i; logic eq_o, ltu_o, lt_o, e, u, s; int fd;
  edurv32_compare dut (.*);
  initial begin
    fd = $fopen("vec/compare.txt", "r");
    while ($fscanf(fd, "%h %h %b %b %b", a_i, b_i, e, u, s) == 5) begin
      #1; chk(64'({eq_o, ltu_o, lt_o}), 64'({e, u, s}), $sformatf("a=%h b=%h {eq,ltu,lt}", a_i, b_i));
    end
    finish_test();
  end
endmodule
