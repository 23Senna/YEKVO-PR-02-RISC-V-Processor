// The board tops as a terminal sees them: real oscillator period, reset button, and a receiver that only knows 115200 baud, 8 data bits, no parity, 1 stop bit.
`ifdef GATE
`define ROM                      // the netlist already contains the program
`else
`define ROM #(.ROM_FILE("vec/boot.hex"))
`endif
module serial_terminal (input logic tx, input logic clear, output int count, output int framing);
  logic [7:0] text [0:63], x; initial begin count = 0; framing = 0; end
  always @(posedge clear) begin count = 0; framing = 0; end
  always begin @(negedge tx); #4340; if (tx !== 1'b0) framing++; for (int i = 0; i < 8; i++) begin #8681 x[i] = tx; end #8681; if (tx !== 1'b1) framing++; text[count] = x; count++; end
endmodule
module board_test #(parameter int HALF_NS = 5, parameter bit ARTY = 1) ();
  `include "tb_common.svh"
  logic osc = 0, button_n = 1, clear = 0, tx; logic [2:0] led; int n, framing; logic [7:0] msg [0:11]; string s;
  always #(HALF_NS) osc = ~osc;
  if (ARTY) begin : g_a arty_a7_100t_top `ROM dut (.CLK100MHZ(osc), .ck_rst(button_n), .uart_rxd_out(tx), .led(led)); end
  else      begin : g_u ulx3s_top `ROM dut (.clk_25mhz(osc), .btn0_n(button_n), .ftdi_rxd(tx), .led(led)); end
  serial_terminal u_term (.tx(tx), .clear(clear), .count(n), .framing(framing));
  initial begin
    $readmemh("vec/message.txt", msg); #30; chk(64'(led[0]), 0, "in reset after the first clock edge"); chk(64'(tx), 1, "line idle in reset"); #1000; chk(64'(led[0]), 1, "running without the button");
    #300000; button_n = 0; #100; chk(64'(led[0]), 0, "button: reset at once"); chk(64'(tx), 1, "button: line idle"); #200000; chk(64'(tx), 1, "line stays idle while pressed"); clear = 1; #1 clear = 0; button_n = 1;
    #1200000; chk(64'(n), 12, "characters"); chk(64'(framing), 0, "framing errors"); s = ""; for (int i = 0; i < 12; i++) begin chk(64'(u_term.text[i]), 64'(msg[i]), $sformatf("character %0d", i)); if (i < 11) s = {s, u_term.text[i] >= 8'h20 && u_term.text[i] < 8'h7F ? $sformatf("%c", u_term.text[i]) : "?"}; end
    chk(64'(led), 3'b001, "LEDs: running, not stopped, no lost request"); $display("terminal: %s", s); finish_test();
  end
endmodule
module tb_arty;  board_test #(.HALF_NS(5), .ARTY(1)) u ();  endmodule
module tb_ulx3s; board_test #(.HALF_NS(20), .ARTY(0)) u (); endmodule
