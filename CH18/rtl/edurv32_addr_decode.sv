// Gives each data request exactly one owner. An address without an owner selects no target with state.
module edurv32_addr_decode (
  input  logic        req_i,
  input  logic [31:0] addr_i,
  output logic        sel_ram_o,
  output logic        sel_uart_o,
  output logic        unmapped_o
);
  import edurv32_soc_pkg::*;
  logic hit_ram, hit_uart;
  assign hit_ram  = addr_i[31:RAM_BITS]  == RAM_BASE[31:RAM_BITS];
  assign hit_uart = addr_i[31:UART_BITS] == UART_BASE[31:UART_BITS];
  assign sel_ram_o  = req_i && hit_ram;
  assign sel_uart_o = req_i && hit_uart;
  assign unmapped_o = req_i && !hit_ram && !hit_uart;
endmodule
