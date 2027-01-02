// The decoder against the address oracle: region edges, neighbours, single-bit changes, random addresses, with and without a request.
module tb_addr_decode;
  `include "tb_common.svh"
  logic req, ram, uart, none, er, eu, en; logic [31:0] addr; int fd, n = 0;
  edurv32_addr_decode dut (.req_i(req), .addr_i(addr), .sel_ram_o(ram), .sel_uart_o(uart), .unmapped_o(none));
  initial begin
    fd = $fopen("vec/decode.txt", "r");
    while ($fscanf(fd, "%h %b %b %b %b", addr, req, er, eu, en) == 5) begin #1; chk(64'({ram, uart, none}), 64'({er, eu, en}), $sformatf("address=%h request=%b RAM,UART,none", addr, req)); #1; n++; end
    chk(64'(n > 4000), 1, "cases read"); finish_test();
  end
endmodule
