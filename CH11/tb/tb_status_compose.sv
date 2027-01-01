module tb_status_compose;
  `include "tb_common.svh"
  logic clk = 0; logic [8:0] i = 9'b100000000; logic raw; logic [4:0] s, e; int fd, n = 0;
  always #5 clk = ~clk;
  edurv32_status_compose dut (.ch9_supported_i(i[8]), .ch9_deferred_i(i[7]), .ch9_illegal_i(i[6]), .is_memory_i(i[5]), .mem_supported_i(i[4]), .mem_illegal_i(i[3]), .access_misaligned_i(i[2]), .target_misaligned_i(i[1]), .internal_illegal_i(i[0]),
    .raw_supported_o(raw), .supported_o(s[4]), .deferred_o(s[3]), .illegal_o(s[2]), .access_misaligned_o(s[1]), .target_misaligned_o(s[0]));
  initial begin fd = $fopen("vec/status.txt", "r"); while ($fscanf(fd, "%b %b", i, e) == 2) begin @(posedge clk); #1; chk(64'(s), 64'(e), $sformatf("inputs=%b {supported,deferred,illegal,access,target}", i)); chk(64'(raw), 64'(i[8] | i[4]), "raw_supported"); n++; @(negedge clk); end chk(64'(n), 24, "cases"); finish_test(); end
endmodule
