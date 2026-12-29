module tb_bank_1r1w;
  `include "tb_common.svh"
  logic clk = 0, we = 0; logic [4:0] ra = 0, wa = 0; logic [31:0] wd = 0, rd; int seed = 20261229;
  always #5 clk = ~clk;
  function automatic logic [31:0] val(input int i, input int k); return 32'h01010101 * i + k; endfunction
  edurv32_bank_1r1w dut (.clk_i(clk), .raddr_i(ra), .rdata_o(rd), .we_i(we), .waddr_i(wa), .wdata_i(wd));
  initial begin
    for (int i = 0; i < 32; i++) begin @(negedge clk); #1 we = 1; wa = i[4:0]; wd = val(i, 0); end
    @(negedge clk); #1 we = 0;
    for (int i = 0; i < 32; i++) begin ra = i[4:0]; #1 chk(64'(rd), 64'(val(i, 0)), $sformatf("read index %0d", i)); end
    for (int i = 0; i < 32; i++) begin
      @(negedge clk); #1 ra = i[4:0]; wa = i[4:0]; wd = val(i, 7); we = 0;
      @(posedge clk); #1 chk(64'(rd), 64'(val(i, 0)), $sformatf("we=0 index %0d keeps value", i));
      @(negedge clk); #1 we = 1; #1 chk(64'(rd), 64'(val(i, 0)), $sformatf("we=1 index %0d before edge", i));
      @(posedge clk); #1 chk(64'(rd), 64'(val(i, 7)), $sformatf("we=1 index %0d after edge", i));
    end
    finish_test();
  end
endmodule
