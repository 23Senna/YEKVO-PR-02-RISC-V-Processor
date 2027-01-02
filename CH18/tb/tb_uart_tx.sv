// UART transmitter: every byte, three divisors, the level of TX and busy in every clock cycle, write while busy, other lanes and offsets, reset inside a frame.
module uart_case #(parameter int DIV = 4, parameter int STEP = 1) (input logic clk, output int n, output int bad, output logic done);
  logic rst_n = 0, sel = 0, we = 0, be0 = 0, acc, busy, tx; logic [3:0] off = 0; logic [7:0] d = 0; logic [31:0] q; logic [9:0] frame;
  edurv32_uart_tx #(.DIV(DIV)) dut (.clk_i(clk), .rst_ni(rst_n), .sel_i(sel), .we_i(we), .offset_i(off), .be0_i(be0), .wdata_i(d), .rdata_o(q), .accept_o(acc), .busy_o(busy), .tx_o(tx));
  task automatic c(input logic [31:0] got, input logic [31:0] exp, input string what); n++; if (got !== exp) begin bad++; if (bad < 3) $display("MISMATCH t=%0t DIV=%0d %s expected=%0h actual=%0h", $time, DIV, what, exp, got); end endtask
  task automatic put(input logic s, input logic w, input logic b, input logic [3:0] o, input logic [7:0] x, input logic ok, input string what); sel = s; we = w; be0 = b; off = o; d = x; #1; c(32'(acc), 32'(ok), {what, ": accepted"}); @(negedge clk); sel = 0; we = 0; be0 = 0; off = 4'd4; d = ~x; endtask
  task automatic bits(input logic [7:0] x, input int from, input int upto, input string what); frame = {1'b1, x, 1'b0}; for (int i = from; i < upto; i++) begin #1; c(32'(tx), 32'(frame[i / DIV]), $sformatf("%s byte=%h bit=%0d tx", what, x, i / DIV)); c(q, 1, "STATUS busy"); @(negedge clk); end endtask
  task automatic idle(input string what); #1; c(32'(tx), 1, {what, ": tx"}); c(q, 0, {what, ": STATUS"}); endtask
  initial begin
    n = 0; bad = 0; done = 0; off = 4'd4; repeat (2) @(negedge clk); idle("reset"); rst_n = 1; @(negedge clk); idle("after reset");
    for (int x = 0; x < 256; x += STEP) begin put(1, 1, 1, 0, 8'(x), 1, "write"); bits(8'(x), 0, 10 * DIV, "frame"); idle("after the frame"); if (x % 3 == 0) @(negedge clk); end
    put(1, 1, 1, 0, 8'hA5, 1, "first write"); put(1, 1, 1, 0, 8'h3C, 0, "write while busy"); bits(8'hA5, 1, 10 * DIV, "first byte stays"); idle("only one frame");
    put(0, 1, 1, 0, 8'h11, 0, "not selected"); idle("not selected"); put(1, 0, 1, 0, 8'h11, 0, "read"); idle("read"); put(1, 1, 0, 0, 8'h11, 0, "byte enable 0 is 0"); idle("byte enable"); for (int o = 4; o < 16; o += 4) begin put(1, 1, 1, 4'(o), 8'h11, 0, "other offset"); idle("other offset"); end
    off = 4'd0; #1; c(q, 0, "TXDATA reads 0"); off = 4'd8; #1; c(q, 0, "offset 8 reads 0"); off = 4'd4; @(negedge clk);
    put(1, 1, 1, 0, 8'h00, 1, "write before reset"); bits(8'h00, 0, 3 * DIV, "before reset"); #2 rst_n = 0; idle("reset inside a frame"); @(negedge clk); rst_n = 1; @(negedge clk); idle("frame ended by reset"); put(1, 1, 1, 0, 8'h5A, 1, "write after reset"); bits(8'h5A, 0, 10 * DIV, "after reset"); idle("end"); done = 1;
  end
endmodule
module tb_uart_tx;
  `include "tb_common.svh"
  logic clk = 0; int n [0:2], b [0:2]; logic [2:0] done; always #5 clk = ~clk;
  uart_case #(.DIV(2)) u2 (.clk(clk), .n(n[0]), .bad(b[0]), .done(done[0])); uart_case #(.DIV(5)) u5 (.clk(clk), .n(n[1]), .bad(b[1]), .done(done[1])); uart_case #(.DIV(edurv32_soc_pkg::UART_DIV), .STEP(51)) ur (.clk(clk), .n(n[2]), .bad(b[2]), .done(done[2]));
  initial begin #1; wait (done === 3'b111); checks = n[0] + n[1] + n[2]; errors = b[0] + b[1] + b[2]; finish_test(); end
endmodule
