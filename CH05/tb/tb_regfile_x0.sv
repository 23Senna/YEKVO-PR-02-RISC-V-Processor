module tb_regfile_x0;
  `include "tb_common.svh"
  logic clk = 0, we = 0; logic [4:0] ra1 = 0, ra2 = 0, wa = 0; logic [31:0] wd = 0, rd1, rd2; int seed = 20261229;
  always #5 clk = ~clk;
  edurv32_regfile dut (.clk_i(clk), .raddr1_i(ra1), .raddr2_i(ra2), .rdata1_o(rd1), .rdata2_o(rd2), .we_i(we), .waddr_i(wa), .wdata_i(wd));
  initial begin
    #1 chk(64'(rd1), 0, "x0 port 1 before any write"); chk(64'(rd2), 0, "x0 port 2 before any write");
    @(negedge clk); #1 we = 1; wa = 5; wd = 32'h12345678; @(posedge clk); #1;
    for (int i = 0; i < 20; i++) begin
      @(negedge clk); #1 we = 1; wa = 0; wd = i == 0 ? 32'hDEADBEEF : $random(seed); ra1 = 0; ra2 = 0;
      #1 chk(64'(rd1), 0, "x0 port 1 during write to x0");
      @(posedge clk); #1 chk(64'(rd1), 0, "x0 port 1 after write to x0"); chk(64'(rd2), 0, "x0 port 2 after write to x0");
      ra1 = 5; #1 chk(64'(rd1), 64'h12345678, "x5 unchanged by writes to x0");
    end
    finish_test();
  end
endmodule
