module tb_cf_slice;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, commit = 0, we = 0, br, jal, jalr, taken, redir, mis, ill; logic [2:0] ec; logic [3:0] es; logic [4:0] wa = 0, rd; int fd, w;
  logic [31:0] word = 0, wd = 0, pc, d1, d2, imm, nxt, link, epc, ei, e1, e2, en, el, ea;
  always #5 clk = ~clk;
  edurv32_cf_slice dut (.clk_i(clk), .rst_ni(rst_n), .commit_i(commit), .instruction_i(word), .rf_we_i(we), .rf_waddr_i(wa), .rf_wdata_i(wd), .pc_o(pc), .rd_o(rd), .rs1_data_o(d1), .rs2_data_o(d2), .imm_o(imm),
    .is_branch_o(br), .is_jal_o(jal), .is_jalr_o(jalr), .next_pc_o(nxt), .link_o(link), .branch_taken_o(taken), .redirect_o(redir), .target_misaligned_o(mis), .illegal_o(ill));
  initial begin
    #1 rst_n = 0; #1 rst_n = 1; fd = $fopen("vec/slice.txt", "r");
    while ($fscanf(fd, "%d %d %h %h %b %h %h %h %h %h %h %b %h", w, wa, wd, word, ec, epc, ei, e1, e2, en, el, es, ea) == 13) begin
      we = w[0]; commit = !w[0]; #1;
      if (commit) begin
        chk(64'(pc), 64'(epc), $sformatf("word=%h pc", word)); chk(64'({br, jal, jalr}), 64'(ec), $sformatf("word=%h class", word)); if (ec != 0) chk(64'(imm), 64'(ei), $sformatf("word=%h immediate", word));
        if (ec[2] || ec[0]) chk(64'(d1), 64'(e1), $sformatf("word=%h rs1 data", word)); if (ec[2]) chk(64'(d2), 64'(e2), $sformatf("word=%h rs2 data", word));
        chk(64'(nxt), 64'(en), $sformatf("pc=%h word=%h next", pc, word)); chk(64'(link), 64'(el), $sformatf("pc=%h word=%h link", pc, word)); chk(64'({taken, redir, mis, ill}), 64'(es), $sformatf("pc=%h word=%h {taken,redirect,misaligned,illegal}", pc, word));
      end
      @(posedge clk); #1 chk(64'(pc), 64'(ea), $sformatf("word=%h pc after the edge", word)); @(negedge clk);
    end
    finish_test();
  end
endmodule
