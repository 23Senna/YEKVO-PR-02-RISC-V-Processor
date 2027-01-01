module tb_commit_compose;
  `include "tb_common.svh"
  logic clk = 0; logic [6:0] i = 0; logic [31:0] lw = 0, ld = 0, y, ey; logic acc, we, ea, ew; int fd, n = 0;
  always #5 clk = ~clk;
  edurv32_commit_compose dut (.raw_supported_i(i[6]), .deferred_i(i[5]), .illegal_i(i[4]), .access_misaligned_i(i[3]), .target_misaligned_i(i[2]), .legacy_rf_we_i(i[1]), .load_i(i[0]), .legacy_wb_i(lw), .load_data_i(ld), .accept_o(acc), .rf_we_o(we), .rf_wdata_o(y));
  initial begin fd = $fopen("vec/commit.txt", "r"); while ($fscanf(fd, "%b %h %h %b %b %h", i, lw, ld, ea, ew, ey) == 6) begin @(posedge clk); #1; chk(64'(acc), 64'(ea), $sformatf("inputs=%b accept", i)); chk(64'(we), 64'(ew), $sformatf("inputs=%b register write", i)); chk(64'(y), 64'(ey), $sformatf("inputs=%b value for rd", i)); n++; @(negedge clk); end chk(64'(n), 1024, "cases"); finish_test(); end
endmodule
