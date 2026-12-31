module tb_slice;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, commit = 0, b, we, ec, wrote, taken, redir, mis, ill; logic [1:0] a, w; logic [2:0] kind, cls; logic [3:0] op, es; int fd, fo, k = 0; string note;
  logic [31:0] word = 0, pc, imm, d1, d2, opa, opb, y, wb, nxt, link, epc, ei, e1, e2, ea, eb, ey, ew, en, el, pa, after; logic [31:0] last [0:31];
  always #5 clk = ~clk;
  edurv32_controlled_slice dut (.clk_i(clk), .rst_ni(rst_n), .commit_i(commit), .instruction_i(word), .imm_kind_i(kind), .alu_operation_i(op), .alu_a_sel_i(a), .alu_b_sel_i(b), .wb_sel_i(w), .rf_we_i(we), .is_branch_i(cls[2]), .is_jal_i(cls[1]), .is_jalr_i(cls[0]),
    .pc_o(pc), .imm_o(imm), .rs1_data_o(d1), .rs2_data_o(d2), .alu_a_o(opa), .alu_b_o(opb), .alu_result_o(y), .wb_data_o(wb), .next_pc_o(nxt), .link_o(link), .branch_taken_o(taken), .redirect_o(redir), .target_misaligned_o(mis), .illegal_o(ill), .rf_commit_o(wrote));
  initial begin
    #1 rst_n = 0; #1 rst_n = 1; fd = $fopen("vec/slice.txt", "r"); fo = $fopen("controlled_slice_trace.csv", "w"); $fwrite(fo, "step,pc,word,alu_a,alu_b,alu_result,write_back,next_pc,illegal,rd_written,pc_after_edge,rd_after_edge\n");
    while ($fscanf(fd, "%h %d %h %d %d %d %d %b %d %h %h %h %h %h %h %h %h %h %h %b %d %h %h %s", word, kind, op, a, b, w, we, cls, commit, epc, ei, e1, e2, ea, eb, ey, ew, en, el, es, ec, pa, after, note) == 24) begin
      #1; chk(64'(pc), 64'(epc), $sformatf("n=%0d word=%h pc", k, word)); chk(64'(imm), 64'(ei), $sformatf("n=%0d kind=%0d immediate", k, kind));
      if (k > 73) begin chk(64'(d1), 64'(e1), $sformatf("n=%0d rs1 data", k)); chk(64'(d2), 64'(e2), $sformatf("n=%0d rs2 data", k)); end
      // before all registers are written, operands are checked only when the ALU result is used
      if (k > 73 || w == 0) begin chk(64'(opa), 64'(ea), $sformatf("n=%0d a_sel=%0d operand A", k, a)); chk(64'(opb), 64'(eb), $sformatf("n=%0d b_sel=%0d operand B", k, b)); end
      if (k > 73 || w == 0) chk(64'(y), 64'(ey), $sformatf("n=%0d op=%h ALU result", k, op)); chk(64'(wb), 64'(ew), $sformatf("n=%0d wb_sel=%0d write-back", k, w));
      chk(64'(nxt), 64'(en), $sformatf("n=%0d class=%b next PC", k, cls)); chk(64'(link), 64'(el), $sformatf("n=%0d link", k)); chk(64'({taken, redir, mis, ill}), 64'(es), $sformatf("n=%0d {taken,redirect,misaligned,illegal}", k)); chk(64'(wrote), 64'(ec), $sformatf("n=%0d register commit", k));
      if (note != "-") $fwrite(fo, "%s,%h,%h,%h,%h,%h,%h,%h,%b,%b,", note, pc, word, opa, opb, y, wb, nxt, ill, wrote);
      @(posedge clk); #1 commit = 0; chk(64'(pc), 64'(pa), $sformatf("n=%0d pc after the edge", k)); word = {12'b0, word[11:7], 15'b0}; #1 chk(64'(d1), 64'(after), $sformatf("n=%0d x%0d after the edge", k, word[19:15])); if (note != "-") $fwrite(fo, "%h,%h\n", pc, d1); @(negedge clk); k++;
    end
    $readmemh("vec/slice_final.txt", last); for (int i = 0; i < 32; i++) begin word = i << 15; #1 chk(64'(d1), 64'(last[i]), $sformatf("final x%0d", i)); end
    $fclose(fo); finish_test();
  end
endmodule
