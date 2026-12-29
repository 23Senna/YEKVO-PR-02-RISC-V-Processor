module tb_sequencer;
  `include "tb_common.svh"
  logic clk = 0, reset = 1, start = 0, load_complete = 0, execute_complete = 0, load_enable, execute_enable, done; logic [2:0] state, fv;
  int fd, fo, r, f, s, l, e, xs, xl, xe, xd, n = 0;
  always #5 clk = ~clk;
  edurv32_sequencer dut (.clk_i(clk), .reset_i(reset), .start_i(start), .load_complete_i(load_complete), .execute_complete_i(execute_complete),
    .load_enable_o(load_enable), .execute_enable_o(execute_enable), .done_o(done), .state_o(state));
  initial begin
    fd = $fopen("vec/sequencer.txt", "r"); fo = $fopen("sequencer_trace.csv", "w");
    $fwrite(fo, "cycle,reset,forced_state,start,load_complete,execute_complete,model_state,rtl_state,match\n");
    while ($fscanf(fd, "%d %d %d %d %d %d %d %d %d", r, f, s, l, e, xs, xl, xe, xd) == 9) begin
      @(negedge clk); #1 reset = r[0]; start = s[0]; load_complete = l[0]; execute_complete = e[0]; fv = f[2:0];
      if (f != 0) begin force dut.state_q = fv; #1 release dut.state_q; #1 chk(64'({load_enable, execute_enable, done, state}), 64'(f), "outputs in illegal state {load,execute,done,state}"); end
      @(posedge clk); #1 chk(64'({load_enable, execute_enable, done, state}), 64'({xl[0], xe[0], xd[0], xs[2:0]}),
        $sformatf("reset=%0d forced=%0d start=%0d load=%0d execute=%0d {load,execute,done,state}", r, f, s, l, e));
      $fwrite(fo, "%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%s\n", n, r, f, s, l, e, xs, state, (state === xs[2:0]) ? "yes" : "NO"); n++;
    end
    $fclose(fo); finish_test();
  end
endmodule
