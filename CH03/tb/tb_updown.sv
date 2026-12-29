module tb_updown;
  `include "tb_common.svh"
  logic clk = 0, reset = 1, enable = 0, up = 1; int fd, r, e, u, x; logic [3:0] count;
  always #5 clk = ~clk;
  edurv32_updown_counter #(.WIDTH(4)) dut (.clk_i(clk), .reset_i(reset), .enable_i(enable), .up_i(up), .count_o(count));
  initial begin
    fd = $fopen("vec/updown.txt", "r");
    while ($fscanf(fd, "%d %d %d %d", r, e, u, x) == 4) begin
      @(negedge clk); #1 reset = r[0]; enable = e[0]; up = u[0];
      @(posedge clk); #1 chk(64'(count), 64'(x), $sformatf("reset=%0d enable=%0d up=%0d count", r, e, u));
    end
    finish_test();
  end
endmodule
