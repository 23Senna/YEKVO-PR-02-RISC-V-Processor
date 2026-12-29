module tb_fsm3;
  `include "tb_common.svh"
  logic clk = 0, reset = 1, start = 0, complete = 0, ack = 0, busy, done; logic [1:0] state; int fd, r, f, s, c, a, xs, xb, xd;
  always #5 clk = ~clk;
  edurv32_fsm3 dut (.clk_i(clk), .reset_i(reset), .start_i(start), .complete_i(complete), .ack_i(ack), .busy_o(busy), .done_o(done), .state_o(state));
  initial begin
    fd = $fopen("vec/fsm3.txt", "r");
    while ($fscanf(fd, "%d %d %d %d %d %d %d %d", r, f, s, c, a, xs, xb, xd) == 8) begin
      @(negedge clk); #1 reset = r[0]; start = s[0]; complete = c[0]; ack = a[0];
      if (f != 0) begin force dut.state_q = 2'd3; #1 release dut.state_q; #1 chk(64'({busy, done, state}), 64'h3, "outputs in illegal state {busy,done,state}"); end
      @(posedge clk); #1 chk(64'({busy, done, state}), 64'({xb[0], xd[0], xs[1:0]}), $sformatf("reset=%0d forced=%0d start=%0d complete=%0d ack=%0d {busy,done,state}", r, f, s, c, a));
    end
    finish_test();
  end
endmodule
