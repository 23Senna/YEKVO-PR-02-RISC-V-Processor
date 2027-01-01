// ISA13-001: the same ADD in the single-cycle and in the multi-cycle core, side by side.
module tb_two_cores;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 0, sc_commit, mc_commit, sc_we, mc_we; logic [2:0] mc_phase; logic [31:0] sc_pc, mc_pc, sc_insn, mc_insn, sc_wb, mc_wb, sc_x3, mc_x3; int sc_at = -1, mc_at = -1, k;
  always #5 clk = ~clk;
  /* verilator lint_off PINCONNECTEMPTY */
  edurv32_singlecycle_core u_sc (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(sc_pc), .imem_rdata_i(sc_insn), .mem_addr_o(), .mem_read_o(), .mem_write_o(), .mem_wdata_o(), .mem_wstrb_o(), .mem_rdata_i(32'd0), .supported_o(), .deferred_o(), .illegal_o(), .access_misaligned_o(), .target_misaligned_o(),
    .commit_valid_o(sc_commit), .commit_pc_o(), .commit_insn_o(), .commit_rd_we_o(sc_we), .commit_rd_addr_o(), .commit_rd_data_o(sc_wb));
  edurv32_multicycle_core u_mc (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(mc_pc), .imem_rdata_i(mc_insn), .mem_addr_o(), .mem_read_o(), .mem_write_o(), .mem_wdata_o(), .mem_wstrb_o(), .mem_rdata_i(32'd0), .supported_o(), .deferred_o(), .illegal_o(), .access_misaligned_o(), .target_misaligned_o(),
    .commit_valid_o(mc_commit), .commit_pc_o(), .commit_insn_o(), .commit_rd_we_o(mc_we), .commit_rd_addr_o(), .commit_rd_data_o(mc_wb), .phase_o(mc_phase));
  assign sc_insn = sc_pc == 0 ? 32'h002081B3 : 32'h00000073; assign mc_insn = mc_pc == 0 ? 32'h002081B3 : 32'h00000073; // ADD, then ECALL
  assign sc_x3 = u_sc.u_regfile.regs_q[3]; assign mc_x3 = u_mc.u_regfile.regs_q[3];
  initial begin
    for (int i = 1; i < 32; i++) begin u_sc.u_regfile.regs_q[i] <= i == 1 ? 32'h15 : i == 2 ? 32'h27 : 32'h0; u_mc.u_regfile.regs_q[i] <= i == 1 ? 32'h15 : i == 2 ? 32'h27 : 32'h0; end
    @(negedge clk); rst_n = 1;
    for (k = 1; k <= 6; k++) begin #1; if (sc_commit && sc_at < 0) sc_at = k; if (mc_commit && mc_at < 0) mc_at = k; chk(64'(mc_x3), k > 4 ? 64'h3C : 64'h0, $sformatf("multi-cycle x3 in cycle %0d", k)); chk(64'(sc_x3), k > 1 ? 64'h3C : 64'h0, $sformatf("single-cycle x3 in cycle %0d", k)); @(negedge clk); end
    chk(64'(sc_at), 1, "single-cycle commit cycle"); chk(64'(mc_at), 4, "multi-cycle commit cycle"); chk(64'(sc_x3), 64'h3C, "x3 single-cycle"); chk(64'(mc_x3), 64'h3C, "x3 multi-cycle"); chk(64'(sc_pc), 4, "PC single-cycle"); chk(64'(mc_pc), 4, "PC multi-cycle"); finish_test();
  end
endmodule
