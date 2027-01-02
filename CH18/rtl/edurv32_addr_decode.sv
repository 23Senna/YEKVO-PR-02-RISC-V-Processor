// Gives each data request exactly one owner. An address without an owner selects no target with state.
module edurv32_addr_decode (
  input  logic        req_i,
  /* verilator lint_off UNUSEDSIGNAL */   // bits 3:0 select inside a region, not the region
  input  logic [31:0] addr_i,
  /* verilator lint_on UNUSEDSIGNAL */
  output logic        sel_ram_o,
  output logic        sel_uart_o,
  output logic        unmapped_o
);
  localparam int RAM_BITS = edurv32_soc_pkg::RAM_BITS;
  localparam int UART_BITS = edurv32_soc_pkg::UART_BITS;
  localparam logic [31:0] RAM_BASE = edurv32_soc_pkg::RAM_BASE;
  localparam logic [31:0] UART_BASE = edurv32_soc_pkg::UART_BASE;
  logic hit_ram, hit_uart;
  assign hit_ram  = addr_i[31:RAM_BITS]  == RAM_BASE[31:RAM_BITS];
  assign hit_uart = addr_i[31:UART_BITS] == UART_BASE[31:UART_BITS];
  assign sel_ram_o  = req_i && hit_ram;
  assign sel_uart_o = req_i && hit_uart;
  assign unmapped_o = req_i && !hit_ram && !hit_uart;
endmodule
