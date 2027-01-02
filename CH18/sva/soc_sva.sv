// SoC assertions: one owner for each request, no state change without its owner, the line of the UART.
module edurv32_soc_sva (input logic clk_i, rst_ni, dmem_req, dmem_we, sel_ram, sel_uart, unmapped, uart_accept, uart_busy, uart_tx_o, unmapped_o, input logic [3:0] dmem_be, input logic [31:0] imem_addr, imem_rdata, dmem_addr, dmem_wdata, dmem_rdata);
  default disable iff (!rst_ni);
  a_one_owner:     assert property (@(posedge clk_i) dmem_req |-> $onehot({sel_ram, sel_uart, unmapped}));
  a_no_request:    assert property (@(posedge clk_i) !dmem_req |-> !sel_ram && !sel_uart && !unmapped);
  a_ram_range:     assert property (@(posedge clk_i) sel_ram |-> dmem_addr >= 32'h1000_0000 && dmem_addr <= 32'h1000_03FF);
  a_uart_range:    assert property (@(posedge clk_i) sel_uart |-> dmem_addr >= 32'h2000_0000 && dmem_addr <= 32'h2000_000F);
  a_unmapped_zero: assert property (@(posedge clk_i) unmapped && !dmem_we |-> dmem_rdata == 32'd0);
  a_accept:        assert property (@(posedge clk_i) uart_accept |-> sel_uart && dmem_we && dmem_be[0] && dmem_addr[3:2] == 2'd0 && !uart_busy);
  a_start_bit:     assert property (@(posedge clk_i) uart_accept |=> uart_busy && !uart_tx_o);
  a_idle_line:     assert property (@(posedge clk_i) !uart_busy |-> uart_tx_o);
  a_flag:          assert property (@(posedge clk_i) unmapped |=> unmapped_o);
  a_fetch_out:     assert property (@(posedge clk_i) imem_addr > 32'h3FF |-> imem_rdata == 32'd0);
endmodule
bind edurv32_soc edurv32_soc_sva u_soc_sva (.*);
bind edurv32_soc edurv32_ram_be_sva u_ram_lanes (.clk_i(clk_i), .rst_ni(rst_ni), .sel_i(sel_ram), .we_i(dmem_we), .index_i(dmem_addr[9:2]), .be_i(dmem_be), .wdata_i(dmem_wdata), .rdata_o(ram_rdata));
