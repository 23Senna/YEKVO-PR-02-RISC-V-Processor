// Board adaptation for the ULX3S (Lattice ECP5): 25 MHz oscillator, button 0 (0 = pressed), USB-UART, three LEDs.
module ulx3s_top #(parameter ROM_FILE = "boot.hex") (
  input  logic       clk_25mhz,
  input  logic       btn0_n,
  output logic       ftdi_rxd,
  output logic [2:0] led
);
  logic rst_n;
  edurv32_reset_sync u_reset (.clk_i(clk_25mhz), .ext_rst_ni(btn0_n), .rst_no(rst_n));
  edurv32_soc #(.ROM_FILE(ROM_FILE)) u_soc (.clk_i(clk_25mhz), .rst_ni(rst_n), .uart_tx_o(ftdi_rxd), .stopped_o(led[1]), .unmapped_o(led[2]));
  assign led[0] = rst_n;
endmodule
