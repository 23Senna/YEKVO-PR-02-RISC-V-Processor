// RTL18-001: word before and after each operation, for every byte enable, selected and not selected.
module tb_ram_be;
  `include "tb_common.svh"
  logic clk = 0, sel = 0, we = 0; logic [7:0] i = 0; logic [3:0] be = 0; logic [31:0] d = 0, q, old_word, new_word, v; int fd, n = 0;
  always #5 clk = ~clk;
  edurv32_ram_be dut (.clk_i(clk), .sel_i(sel), .we_i(we), .index_i(i), .be_i(be), .wdata_i(d), .rdata_o(q));
  initial begin
    fd = $fopen("vec/ram.txt", "r"); for (int k = 0; k < 256; k++) begin void'($fscanf(fd, "%h", v)); dut.words[k] <= v; end @(negedge clk);
    while ($fscanf(fd, "%b %b %d %b %h %h %h", sel, we, i, be, d, old_word, new_word) == 7) begin
      #1; chk(64'(q), 64'(old_word), $sformatf("select=%b write=%b be=%b before", sel, we, be)); @(posedge clk); #1; chk(64'(q), 64'(new_word), $sformatf("select=%b write=%b be=%b before=%h data=%h after", sel, we, be, old_word, d)); @(negedge clk); n++;
    end
    chk(64'(n > 3000), 1, "operations read"); finish_test();
  end
endmodule
