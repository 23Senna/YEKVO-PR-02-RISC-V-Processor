// Reset in the middle of a cycle at every filling depth, also while a redirect or a stop is active. Nothing old may commit, redirect or remove anything afterwards.
module tb_control_reset;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, fv = 0, mr, mw, cv, we; logic [4:0] st, rd, sv; logic [3:0] strb; logic [31:0] ia, insn, imem_word, ra, wa, md, rdata, cpc, ci, cn, wb; logic stall, sld, was, turn, halt; logic [2:0] kill; logic [1:0] fa, fb; int depth, fr, in_turn = 0, in_stop = 0;
  always #5 clk = ~clk;
  edurv32_control_core dut (.clk_i(clk), .rst_ni(rst_n), .fetch_valid_i(fv), .imem_addr_o(ia), .imem_rdata_i(insn), .dmem_raddr_o(ra), .dmem_read_o(mr), .dmem_rdata_i(rdata), .dmem_waddr_o(wa), .dmem_write_o(mw), .dmem_wdata_o(md), .dmem_wstrb_o(strb),
    .supported_o(st[4]), .deferred_o(st[3]), .illegal_o(st[2]), .access_misaligned_o(st[1]), .target_misaligned_o(st[0]), .commit_valid_o(cv), .commit_pc_o(cpc), .commit_insn_o(ci), .commit_next_pc_o(cn), .commit_rd_we_o(we), .commit_rd_addr_o(rd), .commit_rd_data_o(wb), .stage_valid_o(sv), .stall_o(stall), .fwd_a_o(fa), .fwd_b_o(fb), .store_fwd_o(sld), .redirect_o(turn), .redirect_pc_o(), .redirect_target_o(), .stop_o(halt), .kill_o(kill));
  edurv32_imem_model #(.WORDS(256)) u_imem (.addr_i(ia), .rdata_o(imem_word)); edurv32_dmem_1r1w_model #(.WORDS(256)) u_dmem (.clk_i(clk), .raddr_i(ra), .read_i(mr), .rdata_o(rdata), .waddr_i(wa), .write_i(mw), .wdata_i(md), .wstrb_i(strb));
  assign insn = fv ? imem_word : 32'h001F8F93;
  initial begin
    fr = $fopen("reset_depth_rtl.csv", "w"); $fwrite(fr, "cycles_before_reset,instructions_in_pipeline,redirect_or_stop\n");
    for (int i = 0; i < 256; i++) begin u_imem.words[i] = i == 1 ? 32'h00000863 : i == 6 ? 32'h00000073 : i % 2 == 0 ? 32'h00100313 : 32'h00602023; u_dmem.words[i] <= 32'hCAFEF00D; end  // addi x6,x0,1; beq x0,x0,.+16 at 4; ecall at 18; sw x6,0(x0)
    #2 rst_n = 0; #1 rst_n = 1; repeat (6) @(negedge clk);                                                                          // empty start, also when one reset is missing
    for (int n = 0; n < 16; n++) begin
      rst_n = 0; #1 rst_n = 1; fv = 0; repeat (5) @(negedge clk); dut.u_pc.pc_o <= 0; #1; for (int i = 1; i < 32; i++) dut.u_regfile.regs_q[i] <= 32'h55; u_dmem.words[0] <= 32'hCAFEF00D; #1;
      fv = 1; repeat (n) @(negedge clk); #1; depth = $countones(sv[3:0]); was = turn || halt; in_turn += 32'(turn); in_stop += 32'(halt); #1 rst_n = 0; #1;
      chk(64'(sv[3:0]), 0, $sformatf("depth=%0d valid bits after reset", depth)); chk(64'(ia), 0, $sformatf("depth=%0d PC after reset", depth)); chk(64'({we, mw, mr, cv, st, stall, fa, fb, sld, turn, halt, kill}), 0, $sformatf("depth=%0d effects in reset", depth));
      for (int i = 1; i < 32; i++) dut.u_regfile.regs_q[i] <= 32'h55; u_dmem.words[0] <= 32'hCAFEF00D; @(negedge clk); fv = 0; rst_n = 1;
      repeat (6) begin #1; chk(64'({we, mw, mr, cv, st, stall, fa, fb, sld, turn, halt, kill}), 0, $sformatf("depth=%0d old effect after reset", depth)); @(negedge clk); end
      for (int i = 1; i < 32; i++) chk(64'(dut.u_regfile.regs_q[i]), 64'h55, $sformatf("depth=%0d x%0d", depth, i)); chk(64'(u_dmem.words[0]), 64'hCAFEF00D, $sformatf("depth=%0d memory", depth));
      fv = 1; for (int c = 1; c <= 5; c++) begin #1; chk(64'(cv), 64'(c == 5), $sformatf("depth=%0d first commit in cycle 5, cycle=%0d", depth, c)); if (c == 5) chk(64'(cpc), 0, "first PC after reset"); @(negedge clk); end
      $fwrite(fr, "%0d,%0d,%0d\n", n, depth, was);
    end
    chk(64'(in_turn > 0 && in_stop > 0), 1, "reset during a redirect and during a stop was tested"); $fclose(fr); finish_test();
  end
endmodule
