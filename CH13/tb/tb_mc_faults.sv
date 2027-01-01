// Reset in the middle of every phase, and an invalid controller state in every phase. Program: the store and load of Program B.
module fault_test #(parameter bit INVALID = 0) ();
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, mr, mw, cv, we; logic [4:0] st, rd; logic [3:0] strb; logic [2:0] ph; logic [31:0] ia, insn, ma, md, rdata, cpc, ci, wb; int n; string w;
  always #5 clk = ~clk;
  edurv32_multicycle_core dut (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(ia), .imem_rdata_i(insn), .mem_addr_o(ma), .mem_read_o(mr), .mem_write_o(mw), .mem_wdata_o(md), .mem_wstrb_o(strb), .mem_rdata_i(rdata),
    .supported_o(st[4]), .deferred_o(st[3]), .illegal_o(st[2]), .access_misaligned_o(st[1]), .target_misaligned_o(st[0]), .commit_valid_o(cv), .commit_pc_o(cpc), .commit_insn_o(ci), .commit_rd_we_o(we), .commit_rd_addr_o(rd), .commit_rd_data_o(wb), .phase_o(ph));
  edurv32_imem_model #(.WORDS(16)) u_imem (.addr_i(ia), .rdata_o(insn));
  edurv32_dmem_model #(.WORDS(64)) u_dmem (.clk_i(clk), .addr_i(ma), .read_i(mr), .write_i(mw), .wdata_i(md), .wstrb_i(strb), .rdata_o(rdata));
  task automatic start();
    rst_n = 0; for (int i = 0; i < 16; i++) u_imem.words[i] = 32'h00000073; for (int i = 0; i < 64; i++) u_dmem.words[i] <= 32'hCAFEF00D; for (int i = 1; i < 32; i++) dut.u_regfile.regs_q[i] <= 32'h0;
    u_imem.words[0] = 32'h04000093; u_imem.words[1] = 32'h0010A023; u_imem.words[2] = 32'h0000A303; // addi x1,x0,0x40; sw x1,0(x1); lw x6,0(x1); ecall
    @(negedge clk); @(negedge clk); rst_n = 1; #1;
  endtask
  task automatic finish_program(); // both loads and stores must still give the correct result
    n = 0; while (!(ph == 4 && st[3]) && n < 60) begin @(negedge clk); #1; n++; end
    chk(64'(ia), 12, {w, "end PC"}); chk(64'(dut.u_regfile.regs_q[1]), 64'h40, {w, "x1"}); chk(64'(dut.u_regfile.regs_q[6]), 64'h40, {w, "x6"}); chk(64'(u_dmem.words[16]), 64'h40, {w, "memory word 40"});
  endtask
  initial begin
    for (int p = 0; p < 5; p++) for (int s = INVALID ? 5 : 0; s < (INVALID ? 8 : 1); s++) begin
      start(); repeat (4 + p) @(negedge clk); #1; w = $sformatf("phase=%0d code=%0d ", p, s); chk(64'(ph), 64'(p), {w, "start phase"}); chk(64'(ia), 4, {w, "start PC"});
      if (!INVALID) begin
        rst_n = 0; #1; chk(64'(ph), 0, {w, "phase after reset"}); chk(64'(ia), 0, {w, "PC after reset"}); chk(64'(dut.instr_valid_q), 0, {w, "valid after reset"}); chk(64'({we, mw, mr, strb, cv}), 0, {w, "effects in reset"});
        @(posedge clk); #1; chk(64'(u_dmem.words[16]), 64'hCAFEF00D, {w, "memory after the reset edge"}); chk(64'(ph), 0, {w, "phase held"}); @(negedge clk); rst_n = 1; #1;
      end else begin
        dut.u_controller.state_q <= 3'(s); #1; chk(64'({dut.rf_we, mw, mr, strb, cv, st}), 0, {w, "effects in the invalid state"});
        @(negedge clk); #1; chk(64'(ph), 4, {w, "goes to COMMIT"}); chk(64'(st), 5'b00100, {w, "reported as illegal"}); chk(64'({dut.rf_we, mw, mr, strb, cv}), 0, {w, "effects after the invalid state"});
        @(negedge clk); #1; chk(64'(ph), 0, {w, "back to FETCH"}); chk(64'(ia), 4, {w, "PC held"}); chk(64'(u_dmem.words[16]), 64'hCAFEF00D, {w, "memory unchanged"});
      end
      finish_program();
    end
    finish_test();
  end
endmodule
module tb_mc_reset;   fault_test #(.INVALID(0)) t (); endmodule
module tb_mc_invalid; fault_test #(.INVALID(1)) t (); endmodule
