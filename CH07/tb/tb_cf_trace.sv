// The testbench owns a small instruction memory, so a wrong next address also fetches a wrong word.
module tb_cf_trace;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, commit = 0, we = 0, taken, redir, mis, ill; logic [3:0] es; logic [4:0] wa = 0; int fd, fo, step = 0;
  logic [31:0] mem [0:31]; logic [31:0] word, wd = 0, pc, nxt, link, epc, ew, en, el, ea; string note;
  always #5 clk = ~clk; assign word = mem[pc[6:2]];
  edurv32_cf_slice dut (.clk_i(clk), .rst_ni(rst_n), .commit_i(commit), .instruction_i(word), .rf_we_i(we), .rf_waddr_i(wa), .rf_wdata_i(wd), .pc_o(pc), .rd_o(), .rs1_data_o(), .rs2_data_o(), .imm_o(),
    .is_branch_o(), .is_jal_o(), .is_jalr_o(), .next_pc_o(nxt), .link_o(link), .branch_taken_o(taken), .redirect_o(redir), .target_misaligned_o(mis), .illegal_o(ill));
  initial begin
    $readmemh("vec/program.hex", mem); #1 rst_n = 0; #1 rst_n = 1;
    fd = $fopen("vec/program_regs.txt", "r"); we = 1; while ($fscanf(fd, "%d %h", wa, wd) == 2) begin @(posedge clk); @(negedge clk); end we = 0; commit = 1;
    fd = $fopen("vec/program_trace.txt", "r"); fo = $fopen("program_order_trace.csv", "w"); $fwrite(fo, "step,pc,word,instruction,next_pc,link,redirect,misaligned,illegal,pc_after_edge\n");
    while ($fscanf(fd, "%h %h %h %h %b %h %s", epc, ew, en, el, es, ea, note) == 7) begin
      #1 chk(64'(pc), 64'(epc), $sformatf("step=%0d pc", step)); chk(64'(word), 64'(ew), $sformatf("step=%0d pc=%h word", step, pc)); chk(64'(nxt), 64'(en), $sformatf("step=%0d pc=%h next", step, pc));
      chk(64'(link), 64'(el), $sformatf("step=%0d pc=%h link", step, pc)); chk(64'({taken, redir, mis, ill}), 64'(es), $sformatf("step=%0d pc=%h {taken,redirect,misaligned,illegal}", step, pc));
      // every value of this instruction is written before the edge, only the new PC after it
      $fwrite(fo, "%0d,%h,%h,%s,%h,%h,%b,%b,%b,", step, pc, word, note, nxt, link, redir, mis, ill);
      @(posedge clk); #1 chk(64'(pc), 64'(ea), $sformatf("step=%0d pc after the edge", step)); $fwrite(fo, "%h\n", pc); step++; @(negedge clk);
    end
    $fclose(fo); finish_test();
  end
endmodule
