// UART transmitter: one start bit, eight data bits with bit 0 first, one stop bit. DIV clock cycles for each bit.
// A store to TXDATA is accepted only with byte enable 0 and only when the transmitter is free. Software reads busy in STATUS bit 0.
module edurv32_uart_tx #(parameter int DIV = edurv32_soc_pkg::UART_DIV) (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic        sel_i,
  input  logic        we_i,
  input  logic [3:0]  offset_i,
  input  logic        be0_i,
  input  logic [7:0]  wdata_i,
  output logic [31:0] rdata_o,
  output logic        accept_o,
  output logic        busy_o,
  output logic        tx_o
);
  localparam logic [31:0] UART_TXDATA = edurv32_soc_pkg::UART_TXDATA;
  localparam logic [31:0] UART_STATUS = edurv32_soc_pkg::UART_STATUS;
  localparam int CW = $clog2(DIV + 1);
  logic [CW-1:0] count_q;
  logic [3:0]    bits_q;       // bits still to finish, 0 = free
  logic [8:0]    shift_q;      // next bits, filled with 1 (stop bit)
  logic          last_cycle;
  assign busy_o     = bits_q != 4'd0;
  assign accept_o   = sel_i && we_i && be0_i && offset_i == UART_TXDATA[3:0] && !busy_o;
  assign rdata_o    = offset_i == UART_STATUS[3:0] ? {31'd0, busy_o} : 32'd0;
  assign last_cycle = count_q == CW'(DIV - 1);
  always_ff @(posedge clk_i or negedge rst_ni)
    if (!rst_ni) begin
      count_q <= '0; bits_q <= 4'd0; shift_q <= 9'h1FF; tx_o <= 1'b1;
    end else if (accept_o) begin
      count_q <= '0; bits_q <= 4'd10; shift_q <= {1'b1, wdata_i}; tx_o <= 1'b0;
    end else if (busy_o) begin
      if (last_cycle) begin
        count_q <= '0; bits_q <= bits_q - 4'd1; shift_q <= {1'b1, shift_q[8:1]}; tx_o <= shift_q[0];
      end else count_q <= count_q + CW'(1);
    end
endmodule
