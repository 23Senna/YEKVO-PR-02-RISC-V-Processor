module tb_register;
  `include "tb_common.svh"
  logic clk = 0, reset = 1, enable = 0; logic [31:0] d = 0, q32, m; logic [7:0] q8; logic q1; int seed = 20261229;
  always #5 clk = ~clk;
  edurv32_register #(.WIDTH(32)) dut32 (.clk_i(clk), .reset_i(reset), .enable_i(enable), .d_i(d), .q_o(q32));
  edurv32_register #(.WIDTH(8))  dut8  (.clk_i(clk), .reset_i(reset), .enable_i(enable), .d_i(d[7:0]), .q_o(q8));
  edurv32_register #(.WIDTH(1))  dut1  (.clk_i(clk), .reset_i(reset), .enable_i(enable), .d_i(d[0]), .q_o(q1));
  task automatic step(input logic r, input logic e, input logic [31:0] v, input string what);
    @(negedge clk); #1 reset = r; enable = e; d = v;
    m = r ? 0 : e ? v : m;
    @(posedge clk); #1 chk(64'(q32), 64'(m), {what, ", 32 bits"}); chk(64'(q8), 64'(m[7:0]), {what, ", 8 bits"}); chk(64'(q1), 64'(m[0]), {what, ", 1 bit"});
  endtask
  initial begin
    step(1, 0, 32'hFFFFFFFF, "reset"); step(0, 1, 32'hA5A5A5A5, "capture"); step(0, 0, 32'h12345678, "hold");
    step(0, 0, 32'hFFFFFFFF, "hold"); step(1, 1, 32'hFFFFFFFF, "reset with enable"); step(0, 1, 32'hFFFFFFFF, "capture all ones");
    for (int i = 0; i < 200; i++) step($random(seed) % 16 == 0, 1'($random(seed)), $random(seed), "random");
    finish_test();
  end
endmodule
