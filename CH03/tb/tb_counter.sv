module tb_counter;
  `include "tb_common.svh"
  logic clk = 0, reset = 1, enable = 0; int fd, r, e, x [2:8]; logic [7:0] c [2:8]; logic [3:0] count4;
  always #5 clk = ~clk;
  for (genvar w = 2; w <= 8; w++) begin : g
    logic [w-1:0] count;
    edurv32_counter #(.WIDTH(w)) dut (.clk_i(clk), .reset_i(reset), .enable_i(enable), .count_o(count));
    assign c[w] = 8'(count);
  end
  assign count4 = c[4][3:0];
  initial begin
    fd = $fopen("vec/counter.txt", "r");
    while ($fscanf(fd, "%d %d %d %d %d %d %d %d %d", r, e, x[2], x[3], x[4], x[5], x[6], x[7], x[8]) == 9) begin
      @(negedge clk); #1 reset = r[0]; enable = e[0];
      @(posedge clk); #1 for (int w = 2; w <= 8; w++) chk(64'(c[w]), 64'(x[w]), $sformatf("reset=%0d enable=%0d width %0d count", r, e, w));
    end
    finish_test();
  end
endmodule
