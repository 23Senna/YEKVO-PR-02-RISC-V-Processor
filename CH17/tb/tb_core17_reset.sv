// Reset-to-first-commit: several clocks in reset, release, first fetch, one more stage valid in each cycle, no effect before the first legal commit.
// The reset comes at every filling depth of an old program with a branch, loads, stores and a stop.
module tb_core17_reset;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, req, mwe, cv, we, cs; logic [3:0] be; logic [4:0] st, rd; logic [31:0] ia, insn, addr, wd, rdata, cpc, wb; int depth, fr; logic [4:0] want;
  always #5 clk = ~clk;
  edurv32_core dut (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(ia), .imem_rdata_i(insn), .dmem_req_o(req), .dmem_we_o(mwe), .dmem_addr_o(addr), .dmem_wdata_o(wd), .dmem_be_o(be), .dmem_rdata_i(rdata),
    .commit_valid_o(cv), .commit_status_o(st), .commit_pc_o(cpc), .commit_insn_o(), .commit_next_pc_o(), .commit_rd_we_o(we), .commit_rd_addr_o(rd), .commit_rd_data_o(wb), .commit_store_o(cs), .commit_mem_addr_o(), .commit_mem_wdata_o(), .commit_mem_be_o());
  edurv32_imem_model #(.WORDS(256)) u_imem (.addr_i(ia), .rdata_o(insn)); edurv32_dmem_1rw_model #(.WORDS(256)) u_dmem (.clk_i(clk), .req_i(req), .we_i(mwe), .addr_i(addr), .wdata_i(wd), .be_i(be), .rdata_o(rdata));
  wire [4:0] sv = {1'b1, dut.if_id_valid, dut.id_ex_valid, dut.ex_mem_valid, dut.mem_wb_valid};
  task automatic old_program(); for (int i = 0; i < 256; i++) u_imem.words[i] = i == 1 ? 32'h00000863 : i == 6 ? 32'h00000073 : i % 2 == 0 ? 32'h00100313 : 32'h00602023; endtask      // addi x6,x0,1; beq x0,x0,.+16 at 4; ecall at 18; sw x6,0(x0)
  initial begin
    fr = $fopen("reset_depth_rtl.csv", "w"); $fwrite(fr, "cycles_before_reset,instructions_in_pipeline,first_fetch,first_commit_cycle,first_commit\n"); old_program(); #2 rst_n = 0; #1 rst_n = 1; repeat (8) @(negedge clk);
    for (int n = 0; n < 16; n++) begin
      rst_n = 0; old_program(); #1 rst_n = 1; repeat (n) @(negedge clk); #1; depth = $countones(sv[3:0]); #1 rst_n = 0; #1;
      for (int i = 0; i < 256; i++) begin u_imem.words[i] = 32'h00100093 + (i << 7) % 32'h800; u_dmem.words[i] <= 32'hCAFEF00D; end for (int i = 1; i < 32; i++) dut.u_regfile.regs_q[i] <= 32'h55;                // addi x1,x0,1; addi x2,x0,1; ...
      for (int c = 0; c < 3; c++) begin #1; chk(64'(sv[3:0]), 0, $sformatf("depth=%0d valid bits in reset", depth)); chk(64'(ia), 0, $sformatf("depth=%0d PC in reset", depth)); chk(64'({we, cs, cv, st, req, mwe, be}), 0, $sformatf("depth=%0d effects in reset", depth)); @(negedge clk); end
      rst_n = 1;
      for (int c = 1; c <= 5; c++) begin
        #1; want = 5'b11111 << (5 - c); chk(64'(ia), 64'(4 * (c - 1)), $sformatf("depth=%0d fetch address, cycle=%0d", depth, c)); chk(64'(sv), 64'(want), $sformatf("depth=%0d valid bits IF to WB, cycle=%0d", depth, c));
        chk(64'({cs, req, mwe}), 0, $sformatf("depth=%0d memory request, cycle=%0d", depth, c)); chk(64'({cv, we, st}), c == 5 ? 64'h70 : 64'd0, $sformatf("depth=%0d commit, cycle=%0d", depth, c)); if (c == 5) chk({cpc, wb}, 64'd1, "first commit: PC 0, value 1"); @(negedge clk);
      end
      #1; chk(64'(dut.u_regfile.regs_q[1]), 1, "x1 after the first commit"); for (int i = 2; i < 32; i++) chk(64'(dut.u_regfile.regs_q[i]), 64'h55, $sformatf("depth=%0d x%0d unchanged", depth, i)); for (int i = 0; i < 256; i++) chk(64'(u_dmem.words[i]), 64'hCAFEF00D, $sformatf("depth=%0d memory unchanged", depth));
      $fwrite(fr, "%0d,%0d,00000000,5,x1 = 00000001\n", n, depth);
    end
    $fclose(fr); finish_test();
  end
endmodule
