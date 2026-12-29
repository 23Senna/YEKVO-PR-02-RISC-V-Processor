module tb_dff;
  `include "tb_common.svh"
  logic clk = 0, d = 0, q, held; int seed = 20261229;
  always #5 clk = ~clk;
  edurv32_dff dut (.clk_i(clk), .d_i(d), .q_o(q));
  initial begin
    for (int i = 0; i < 40; i++) begin
      @(negedge clk); #1 d = (i < 6) ? i[0] : 1'($random(seed)); held = d;
      @(posedge clk); #1 chk(64'(q), 64'(held), "q after rising edge");
      #1 d = ~d; #1 chk(64'(q), 64'(held), "q while data moves, clock high");
      @(negedge clk); #1 chk(64'(q), 64'(held), "q after falling edge");
      d = ~d; #1 chk(64'(q), 64'(held), "q while data moves, clock low");
    end
    finish_test();
  end
endmodule
