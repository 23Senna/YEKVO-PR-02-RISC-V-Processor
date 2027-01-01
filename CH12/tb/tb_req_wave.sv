// SYS12-001: compares the core with a waveform that was predicted from the requirements only.
// Every cycle is sampled just before its rising clock edge.
module tb_req_wave;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, mr, mw, cv, we; logic [4:0] st, rd; logic [3:0] strb; logic [31:0] ia, insn, ma, md, rdata, cpc, ci, wb, word40;
  logic er, ecv, ewe, emw; logic [31:0] eia, ew40; logic [3:0] es; int fd, fo, c = 0;
  always #5 clk = ~clk;
  edurv32_singlecycle_core dut (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(ia), .imem_rdata_i(insn), .mem_addr_o(ma), .mem_read_o(mr), .mem_write_o(mw), .mem_wdata_o(md), .mem_wstrb_o(strb), .mem_rdata_i(rdata),
    .supported_o(st[4]), .deferred_o(st[3]), .illegal_o(st[2]), .access_misaligned_o(st[1]), .target_misaligned_o(st[0]), .commit_valid_o(cv), .commit_pc_o(cpc), .commit_insn_o(ci), .commit_rd_we_o(we), .commit_rd_addr_o(rd), .commit_rd_data_o(wb));
  edurv32_imem_model #(.WORDS(256)) u_imem (.addr_i(ia), .rdata_o(insn));
  edurv32_dmem_model #(.WORDS(256)) u_dmem (.clk_i(clk), .addr_i(ma), .read_i(mr), .write_i(mw), .wdata_i(md), .wstrb_i(strb), .rdata_o(rdata));
  assign word40 = u_dmem.words[16];
  initial begin
    fd = $fopen("vec/predicted.txt", "r"); fo = $fopen("observed_waveform.csv", "w"); $fwrite(fo, "cycle,rst_n,imem_addr,commit_valid,rd_we,mem_write,mem_wstrb,word_40\n");
    #0; for (int i = 0; i < 256; i++) begin u_imem.words[i] = 0; u_dmem.words[i] <= 0; end
    u_imem.words[0] = 32'h04000093; u_imem.words[1] = 32'h0010A023; u_imem.words[2] = 32'h0030B023;  // addi x1,x0,0x40 | sw x1,0(x1) | illegal store
    while (errors == 0 && $fscanf(fd, "%b %h %b %b %b %b %h", er, eia, ecv, ewe, emw, es, ew40) == 7) begin
      // the stimulus: reset value of this cycle, changed 2 ns after the previous edge
      rst_n = er; #1;
      $fwrite(fo, "%0d,%b,%h,%b,%b,%b,%b,%h\n", c, rst_n, ia, cv, we, mw, strb, word40);
      chk(64'(ia), 64'(eia), $sformatf("cycle=%0d imem_addr", c)); chk(64'(cv), 64'(ecv), $sformatf("cycle=%0d commit_valid", c)); chk(64'(we), 64'(ewe), $sformatf("cycle=%0d rd_we", c));
      chk(64'(mw), 64'(emw), $sformatf("cycle=%0d mem_write", c)); chk(64'(strb), 64'(es), $sformatf("cycle=%0d mem_wstrb", c)); chk(64'(word40), 64'(ew40), $sformatf("cycle=%0d word_40", c));
      @(posedge clk); #1; if (c == 7) u_dmem.words[16] <= 0; #1; c++;
    end
    if (errors == 0) chk(64'(c), 12, "number of predicted cycles"); $fclose(fo); finish_test();
  end
endmodule
