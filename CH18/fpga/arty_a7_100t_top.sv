// Board adaptation for the Digilent Arty A7-100T: 100 MHz oscillator, reset button (0 = pressed), USB-UART, three LEDs. No function of the processor is here.
module arty_a7_100t_top #(parameter ROM_FILE = "boot.hex") (
  input  logic       CLK100MHZ,
  input  logic       ck_rst,
  output logic       uart_rxd_out,
  output logic [2:0] led          // 0: running, 1: stopped by an unsupported instruction, 2: data request without owner
);
  /* verilator lint_off PROCASSINIT */    // start value of the FPGA flip-flops
  logic [1:0] div_q = 2'b00;
  /* verilator lint_on PROCASSINIT */
  logic       clk25, rst_n;
  always_ff @(posedge CLK100MHZ) div_q <= div_q + 2'd1;
  BUFG u_bufg (.I(div_q[1]), .O(clk25));                       // 25 MHz
  edurv32_reset_sync u_reset (.clk_i(clk25), .ext_rst_ni(ck_rst), .rst_no(rst_n));
  edurv32_soc #(.ROM_FILE(ROM_FILE)) u_soc (.clk_i(clk25), .rst_ni(rst_n), .uart_tx_o(uart_rxd_out), .stopped_o(led[1]), .unmapped_o(led[2]));
  assign led[0] = rst_n;
endmodule
