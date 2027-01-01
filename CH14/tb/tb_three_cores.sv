// The same programs on the single-cycle, multi-cycle and pipelined core. Every commit of each core is compared with the same oracle row.
// Only the pipeline gets idle fetch slots, because it has no hazard logic yet. The cycles of each core are counted.
module tb_three_cores;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, fv = 0; string names [0:5], name; int fd, fo, ni, nd, nt, nf, nc, a, k [0:2], last [0:2], o [0:4], c, limit, programs = 0, rows = 0; logic [31:0] v, start, skip; logic b1;
  logic [31:0] tp [0:1023], tw [0:1023], tn [0:1023], td [0:1023]; logic [4:0] ts [0:1023], trd [0:1023]; logic twe [0:1023]; int occ [0:8191]; logic [31:0] fin [0:255], regs [0:31];
  always #5 clk = ~clk;
  // single-cycle
  logic [31:0] sc_pc, sc_w, sc_ma, sc_md, sc_r, sc_cpc, sc_ci, sc_wb; logic sc_mr, sc_mw, sc_cv, sc_we; logic [3:0] sc_strb; logic [4:0] sc_st, sc_rd;
  edurv32_singlecycle_core sc (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(sc_pc), .imem_rdata_i(sc_w), .mem_addr_o(sc_ma), .mem_read_o(sc_mr), .mem_write_o(sc_mw), .mem_wdata_o(sc_md), .mem_wstrb_o(sc_strb), .mem_rdata_i(sc_r), .supported_o(sc_st[4]), .deferred_o(sc_st[3]), .illegal_o(sc_st[2]), .access_misaligned_o(sc_st[1]), .target_misaligned_o(sc_st[0]),
    .commit_valid_o(sc_cv), .commit_pc_o(sc_cpc), .commit_insn_o(sc_ci), .commit_rd_we_o(sc_we), .commit_rd_addr_o(sc_rd), .commit_rd_data_o(sc_wb));
  edurv32_imem_model sc_i (.addr_i(sc_pc), .rdata_o(sc_w)); edurv32_dmem_model sc_d (.clk_i(clk), .addr_i(sc_ma), .read_i(sc_mr), .write_i(sc_mw), .wdata_i(sc_md), .wstrb_i(sc_strb), .rdata_o(sc_r));
  // multi-cycle
  logic [31:0] mc_pc, mc_w, mc_ma, mc_md, mc_r, mc_cpc, mc_ci, mc_wb; logic mc_mr, mc_mw, mc_cv, mc_we; logic [3:0] mc_strb; logic [4:0] mc_st, mc_rd; logic [2:0] mc_phase;
  edurv32_multicycle_core mc (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(mc_pc), .imem_rdata_i(mc_w), .mem_addr_o(mc_ma), .mem_read_o(mc_mr), .mem_write_o(mc_mw), .mem_wdata_o(mc_md), .mem_wstrb_o(mc_strb), .mem_rdata_i(mc_r), .supported_o(mc_st[4]), .deferred_o(mc_st[3]), .illegal_o(mc_st[2]), .access_misaligned_o(mc_st[1]), .target_misaligned_o(mc_st[0]),
    .commit_valid_o(mc_cv), .commit_pc_o(mc_cpc), .commit_insn_o(mc_ci), .commit_rd_we_o(mc_we), .commit_rd_addr_o(mc_rd), .commit_rd_data_o(mc_wb), .phase_o(mc_phase));
  edurv32_imem_model mc_i (.addr_i(mc_pc), .rdata_o(mc_w)); edurv32_dmem_model mc_d (.clk_i(clk), .addr_i(mc_ma), .read_i(mc_mr), .write_i(mc_mw), .wdata_i(mc_md), .wstrb_i(mc_strb), .rdata_o(mc_r));
  // pipeline
  logic [31:0] p_pc, p_w, p_ra, p_wa, p_md, p_r, p_cpc, p_ci, p_cn, p_wb; logic p_mr, p_mw, p_cv, p_we; logic [3:0] p_strb; logic [4:0] p_st, p_rd, p_sv;
  edurv32_pipeline_core pl (.clk_i(clk), .rst_ni(rst_n), .fetch_valid_i(fv), .imem_addr_o(p_pc), .imem_rdata_i(p_w), .dmem_raddr_o(p_ra), .dmem_read_o(p_mr), .dmem_rdata_i(p_r), .dmem_waddr_o(p_wa), .dmem_write_o(p_mw), .dmem_wdata_o(p_md), .dmem_wstrb_o(p_strb), .supported_o(p_st[4]), .deferred_o(p_st[3]), .illegal_o(p_st[2]), .access_misaligned_o(p_st[1]), .target_misaligned_o(p_st[0]),
    .commit_valid_o(p_cv), .commit_pc_o(p_cpc), .commit_insn_o(p_ci), .commit_next_pc_o(p_cn), .commit_rd_we_o(p_we), .commit_rd_addr_o(p_rd), .commit_rd_data_o(p_wb), .stage_valid_o(p_sv));
  edurv32_imem_model p_i (.addr_i(p_pc), .rdata_o(p_w)); edurv32_dmem_1r1w_model p_d (.clk_i(clk), .raddr_i(p_ra), .read_i(p_mr), .rdata_o(p_r), .waddr_i(p_wa), .write_i(p_mw), .wdata_i(p_md), .wstrb_i(p_strb));
  function automatic string cn(input int i); return i == 0 ? "single" : i == 1 ? "multi" : "pipeline"; endfunction
  task automatic f(input int i, input string field, input logic [31:0] got, input logic [31:0] exp); checks++; if (got !== exp) begin errors++; if (errors <= 3) $display("MISMATCH t=%0t core=%s program=%s commit=%0d field=%s expected=%0h actual=%0h", $time, cn(i), name, k[i], field, exp, got); end endtask
  task automatic commit(input int i, input logic [31:0] cpc, ci, wb, input logic [4:0] st, rd, input logic we);
    if (st != 0 && k[i] < nt) begin a = k[i]; f(i, "pc", cpc, tp[a]); f(i, "instruction", ci, tw[a]); f(i, "status", 32'(st), 32'(ts[a])); f(i, "rd_we", 32'(we), 32'(twe[a])); f(i, "rd", we ? 32'(rd) : 0, 32'(trd[a])); f(i, "rd_data", we ? wb : 0, td[a]); k[i]++; last[i] = c; end
  endtask
  initial begin
    names[0] = "isa"; names[1] = "directed"; names[2] = "old"; names[3] = "seeds"; names[4] = "free"; names[5] = "bulk"; fo = $fopen("three_cores_rtl.csv", "w"); $fwrite(fo, "suite,program,instructions,single_cycle,multi_cycle,pipeline\n");
    for (int s = 0; s < 6; s++) begin
      fd = $fopen({"vec/", names[s], ".txt"}, "r");
      while ($fscanf(fd, " P %s %d %d %d %d %d %h", name, ni, nd, nt, nf, nc, start) == 7) begin
        programs++; rst_n = 0; fv = 0; #1; for (int i = 0; i < 3; i++) begin k[i] = 0; last[i] = 0; end
        for (int i = 0; i < 256; i++) begin sc_i.words[i] = 0; mc_i.words[i] = 0; p_i.words[i] = 0; sc_d.words[i] <= 0; mc_d.words[i] <= 0; p_d.words[i] <= 0; fin[i] = 0; end #0;
        for (int i = 0; i < ni; i++) begin void'($fscanf(fd, "%d %h", a, v)); sc_i.words[a] = v; mc_i.words[a] = v; p_i.words[a] = v; end
        for (int i = 1; i < 32; i++) begin void'($fscanf(fd, "%h", v)); sc.u_regfile.regs_q[i] <= v; mc.u_regfile.regs_q[i] <= v; pl.u_regfile.regs_q[i] <= v; regs[i] = v; end
        for (int i = 0; i < nd; i++) begin void'($fscanf(fd, "%d %h", a, v)); sc_d.words[a] <= v; mc_d.words[a] <= v; p_d.words[a] <= v; end
        for (int i = 0; i < nt; i++) begin void'($fscanf(fd, "%h %h %b %h %b %h %h %b %b %h %b %h %b %h %b %h %b %h %b %h", tp[i], tw[i], ts[i], tn[i], twe[i], trd[i], td[i], b1, b1, skip, skip, skip, b1, skip, b1, skip, b1, skip, b1, skip)); if (twe[i]) regs[trd[i]] = td[i]; end
        for (int i = 0; i < nc; i++) begin for (int j = 0; j < 5; j++) void'($fscanf(fd, "%d", o[j])); occ[i] = o[0]; end
        for (int i = 0; i < nf; i++) begin void'($fscanf(fd, "%d %h", a, v)); fin[a] = v; end
        repeat (2) @(posedge clk); @(negedge clk); rst_n = 1; limit = 5 * nt > nc ? 5 * nt : nc;
        for (c = 1; c <= limit; c++) begin fv = c <= nc && occ[c-1] >= 0; #1; commit(0, sc_cpc, sc_ci, sc_wb, sc_st, sc_rd, sc_we); commit(1, mc_cpc, mc_ci, mc_wb, mc_st, mc_rd, mc_we); commit(2, p_cpc, p_ci, p_wb, p_st, p_rd, p_we); @(negedge clk); end
        for (int i = 0; i < 3; i++) f(i, "commit_count", k[i], nt); checks += 31 * 3 + 256 * 3;   // the message is built only for a difference
        for (int i = 1; i < 32; i++) begin if (sc.u_regfile.regs_q[i] !== regs[i]) f(0, "final_register", sc.u_regfile.regs_q[i], regs[i]); if (mc.u_regfile.regs_q[i] !== regs[i]) f(1, "final_register", mc.u_regfile.regs_q[i], regs[i]); if (pl.u_regfile.regs_q[i] !== regs[i]) f(2, "final_register", pl.u_regfile.regs_q[i], regs[i]); end
        for (int i = 0; i < 256; i++) begin if (sc_d.words[i] !== fin[i]) f(0, "final_memory", sc_d.words[i], fin[i]); if (mc_d.words[i] !== fin[i]) f(1, "final_memory", mc_d.words[i], fin[i]); if (p_d.words[i] !== fin[i]) f(2, "final_memory", p_d.words[i], fin[i]); end
        rows += nt; $fwrite(fo, "%s,%s,%0d,%0d,%0d,%0d\n", names[s], name, nt, last[0], last[1], last[2]);
      end
      $fclose(fd);
    end
    chk(64'(programs), 633, "number of programs in the vector files"); $display("programs=%0d instructions=%0d on each core", programs, rows); $fclose(fo); finish_test();
  end
endmodule
