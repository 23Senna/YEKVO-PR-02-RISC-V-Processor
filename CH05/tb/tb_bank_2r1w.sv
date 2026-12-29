module tb_bank_2r1w;
  `include "tb_common.svh"
  logic clk = 0, we = 1; logic [4:0] ra1 = 0, ra2 = 0, wa = 0; logic [31:0] wd = 0, rd1, rd2;
  always #5 clk = ~clk;
  edurv32_bank_2r1w dut (.clk_i(clk), .raddr1_i(ra1), .raddr2_i(ra2), .rdata1_o(rd1), .rdata2_o(rd2), .we_i(we), .waddr_i(wa), .wdata_i(wd));
  initial begin
    for (int i = 0; i < 32; i++) begin @(negedge clk); #1 wa = i[4:0]; wd = 32'h01010101 * i; end
    @(negedge clk); #1 we = 0;
    for (int i = 0; i < 32; i++) for (int j = 0; j < 32; j++) begin // all 1,024 address pairs
      ra1 = i[4:0]; ra2 = j[4:0]; #1;
      chk(64'(rd1), 64'(32'h01010101 * i), $sformatf("port 1 with addresses %0d,%0d", i, j)); chk(64'(rd2), 64'(32'h01010101 * j), $sformatf("port 2 with addresses %0d,%0d", i, j));
    end
    finish_test();
  end
endmodule
