// Minimum SoC: the unchanged Chapter 17 core, a boot ROM for instructions, a decoder that gives each data request one owner, a RAM and a UART transmitter.
module edurv32_soc #(
  parameter     ROM_FILE = "",
  parameter int UART_DIV = edurv32_soc_pkg::UART_DIV
) (
  input  logic clk_i,
  input  logic rst_ni,
  output logic uart_tx_o,
  output logic stopped_o,     // stays 1 after an instruction that the core does not support
  output logic unmapped_o     // stays 1 after a data request without an owner
);
  localparam int RAM_BITS = edurv32_soc_pkg::RAM_BITS;
  logic [31:0] imem_addr, imem_rdata, dmem_addr, dmem_wdata, dmem_rdata, ram_rdata, uart_rdata;
  logic [3:0]  dmem_be;
  logic        dmem_req, dmem_we, sel_ram, sel_uart, unmapped;
  /* verilator lint_off UNUSEDSIGNAL */   // observation only
  logic        commit_valid, commit_rd_we, commit_store, uart_accept, uart_busy;
  logic [4:0]  commit_rd_addr, commit_status;
  logic [3:0]  commit_mem_be;
  logic [31:0] commit_pc, commit_insn, commit_next_pc, commit_rd_data, commit_mem_addr, commit_mem_wdata;
  /* verilator lint_on UNUSEDSIGNAL */

  edurv32_core u_core (
    .clk_i(clk_i), .rst_ni(rst_ni), .imem_addr_o(imem_addr), .imem_rdata_i(imem_rdata),
    .dmem_req_o(dmem_req), .dmem_we_o(dmem_we), .dmem_addr_o(dmem_addr), .dmem_wdata_o(dmem_wdata), .dmem_be_o(dmem_be), .dmem_rdata_i(dmem_rdata),
    .commit_valid_o(commit_valid), .commit_status_o(commit_status), .commit_pc_o(commit_pc), .commit_insn_o(commit_insn), .commit_next_pc_o(commit_next_pc), .commit_rd_we_o(commit_rd_we), .commit_rd_addr_o(commit_rd_addr),
    .commit_rd_data_o(commit_rd_data), .commit_store_o(commit_store), .commit_mem_addr_o(commit_mem_addr), .commit_mem_wdata_o(commit_mem_wdata), .commit_mem_be_o(commit_mem_be)
  );
  edurv32_boot_rom #(.FILE(ROM_FILE)) u_rom (.addr_i(imem_addr), .rdata_o(imem_rdata));
  edurv32_addr_decode u_decode (.req_i(dmem_req), .addr_i(dmem_addr), .sel_ram_o(sel_ram), .sel_uart_o(sel_uart), .unmapped_o(unmapped));
  edurv32_ram_be #(.WORD_BITS(RAM_BITS - 2)) u_ram (.clk_i(clk_i), .sel_i(sel_ram), .we_i(dmem_we), .index_i(dmem_addr[RAM_BITS-1:2]), .be_i(dmem_be), .wdata_i(dmem_wdata), .rdata_o(ram_rdata));
  edurv32_uart_tx #(.DIV(UART_DIV)) u_uart (
    .clk_i(clk_i), .rst_ni(rst_ni), .sel_i(sel_uart), .we_i(dmem_we), .offset_i(dmem_addr[3:0]), .be0_i(dmem_be[0]), .wdata_i(dmem_wdata[7:0]),
    .rdata_o(uart_rdata), .accept_o(uart_accept), .busy_o(uart_busy), .tx_o(uart_tx_o)
  );
  assign dmem_rdata = sel_ram ? ram_rdata : sel_uart ? uart_rdata : 32'd0;   // an address without an owner reads 0

  always_ff @(posedge clk_i or negedge rst_ni)
    if (!rst_ni) begin
      stopped_o <= 1'b0; unmapped_o <= 1'b0;
    end else begin
      stopped_o  <= stopped_o || commit_status[3:0] != 4'd0;
      unmapped_o <= unmapped_o || unmapped;
    end
endmodule
