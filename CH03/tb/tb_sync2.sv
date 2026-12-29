module tb_sync2;
  `include "tb_common.svh"
  logic clk = 0, reset = 1, async = 0, sync, h1 = 0, h2 = 0; int seed = 20261229;
  always #5 clk = ~clk;
  edurv32_sync2 dut (.clk_i(clk), .reset_i(reset), .async_i(async), .sync_o(sync));
  initial begin
    repeat (2) begin @(posedge clk); #1 chk(64'(sync), 0, "output during reset"); end
    @(negedge clk) reset = 0;
    for (int i = 0; i < 120; i++) begin // the input changes at times unrelated to the clock, never on the edge
      @(negedge clk); #(1 + ($urandom(seed) + i) % 4) async = (i < 12) ? (i % 6 < 3) : 1'($random(seed));
      @(posedge clk); h2 = h1; h1 = async;                 // h1: sampled now, h2: sampled one edge earlier
      #1 chk(64'(sync), 64'(h2), "output two flip-flops after the sampled input");
    end
    finish_test();
  end
endmodule
