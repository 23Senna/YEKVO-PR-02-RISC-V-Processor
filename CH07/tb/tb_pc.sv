module tb_pc;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, r; logic [31:0] nxt = 32'hCAFE_0000, pc, prev, e; int fd;
  always #5 clk = ~clk;
  edurv32_pc dut (.clk_i(clk), .rst_ni(rst_n), .next_pc_i(nxt), .pc_o(pc));
  initial begin
    #2 rst_n = 0; #1 chk(64'(pc), 0, "reset asserted before any clock edge, pc");
    #4 chk(64'(pc), 0, "reset held through a rising edge, pc");
    @(negedge clk); #1 rst_n = 1; nxt = 32'h0000_0100; @(posedge clk); #1 chk(64'(pc), 64'h100, "first update after reset, pc");
    #1 rst_n = 0; #1 chk(64'(pc), 0, "reset asserted between edges, pc"); @(negedge clk); prev = 0;
    fd = $fopen("vec/pc.txt", "r");
    while ($fscanf(fd, "%b %h %h", r, nxt, e) == 3) begin
      rst_n = r; #1 chk(64'(pc), r ? 64'(prev) : 0, "before the rising edge, pc");
      @(posedge clk); #1 chk(64'(pc), 64'(e), $sformatf("rst_n=%b next=%h pc", r, nxt)); prev = e; @(negedge clk);
    end
    finish_test();
  end
endmodule
