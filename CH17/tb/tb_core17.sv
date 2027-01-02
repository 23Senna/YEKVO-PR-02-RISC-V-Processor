// Integration test of edurv32_core. Seven separate checkers, each reports its own first difference:
// control, schedule, source, bundle and architecture as in Chapter 16; request = data-memory request of the instruction in MEM; invariant = no effect from an empty slot.
// The checkers read internal signals of the core by name and change nothing. Only the register file, the data memory and the start PC are set before a program starts.
module tb_core17;
  localparam int IW = 2048, DW = 4096;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, cv, we, req, mwe, cs; logic [4:0] st, rd; logic [3:0] be, cbe; logic [31:0] ia, insn, addr, wd, rdata, cpc, ci, cn, wb, ca, cd;
  string SUITE, name; int words, fd, fo, fs, fb2, ni, nd, nt, nr, nf, nc, a, k, programs = 0, rows = 0, cycles = 0, full = 0, stalls = 0, o [0:4], e [0:6], removed = 0, redirects = 0, stops = 0; bit seen [0:6]; logic [31:0] v, start;
  logic [31:0] tp [0:1023], tw [0:1023], tn [0:1023], td [0:1023], ta [0:1023], tm [0:1023], xa [0:1023], xb [0:1023], xi [0:1023], xr [0:1023]; logic [4:0] ts [0:1023], trd [0:1023]; logic [3:0] tb [0:1023]; logic twe [0:1023], tmr [0:1023], tmw [0:1023], ka [0:1023], kb [0:1023], ki [0:1023], kr [0:1023];
  logic [31:0] regs [0:31], fin [0:DW-1]; logic ld; string stage [0:4];
  always #5 clk = ~clk;
  edurv32_core dut (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(ia), .imem_rdata_i(insn), .dmem_req_o(req), .dmem_we_o(mwe), .dmem_addr_o(addr), .dmem_wdata_o(wd), .dmem_be_o(be), .dmem_rdata_i(rdata),
    .commit_valid_o(cv), .commit_status_o(st), .commit_pc_o(cpc), .commit_insn_o(ci), .commit_next_pc_o(cn), .commit_rd_we_o(we), .commit_rd_addr_o(rd), .commit_rd_data_o(wb), .commit_store_o(cs), .commit_mem_addr_o(ca), .commit_mem_wdata_o(cd), .commit_mem_be_o(cbe));
  edurv32_imem_model #(.WORDS(IW)) u_imem (.addr_i(ia), .rdata_o(insn));
  edurv32_dmem_1rw_model #(.WORDS(DW)) u_dmem (.clk_i(clk), .req_i(req), .we_i(mwe), .addr_i(addr), .wdata_i(wd), .be_i(be), .rdata_o(rdata));
  wire [4:0] sv = {1'b1, dut.if_id_valid, dut.id_ex_valid, dut.ex_mem_valid, dut.mem_wb_valid}; wire [2:0] kill = {dut.kill_ex, dut.kill_id, dut.kill_if}; wire stall = dut.stall, turn = dut.redirect, halt = dut.stop; wire [1:0] fa = dut.fwd_a, fb = dut.fwd_b;
  function automatic string nm(input logic [4:0] s); return s == 5'b10000 ? "supported" : s == 5'b01000 ? "deferred" : s == 5'b00100 ? "illegal" : s == 5'b00010 ? "access_misaligned" : s == 5'b00001 ? "target_misaligned" : "none_or_several"; endfunction
  function automatic string cname(input int c); return c == 0 ? "schedule" : c == 1 ? "bundle" : c == 2 ? "invariant" : c == 3 ? "architecture" : c == 4 ? "source" : c == 5 ? "control" : "request"; endfunction
  task automatic f(input int c, input int s, input string field, input logic [31:0] got, input logic [31:0] exp, input int cyc);
    checks++; if (got !== exp) begin errors++; if (!seen[c]) begin seen[c] = 1; $display("MISMATCH t=%0t checker=%s program=%s cycle=%0d stage=%s field=%s expected=%0h actual=%0h", $time, cname(c), name, cyc, stage[s], field, exp, got); end end
  endtask
  function automatic bit nsmall(input string s); return s == "golden" || s == "chain"; endfunction
  function automatic string cell_pc(input logic val, input logic [31:0] p); return val ? $sformatf("%h", p) : "-"; endfunction
  initial begin
    stage[0] = "IF"; stage[1] = "ID"; stage[2] = "EX"; stage[3] = "MEM"; stage[4] = "WB"; for (int i = 0; i < 7; i++) seen[i] = 0;
    if (!$value$plusargs("SUITE=%s", SUITE)) SUITE = "directed"; words = SUITE == "old_far" ? DW : 256;
    fd = $fopen({"vec/", SUITE, ".txt"}, "r"); fo = $fopen({"trace_", SUITE, "_rtl.csv"}, "w"); $fwrite(fo, "program,cycle,pc,instruction,status,next_pc,rd_we,rd,rd_data,mem_read,mem_write,mem_addr,mem_wstrb,mem_wdata\n");
    fs = $fopen({"stages_", SUITE, "_rtl.csv"}, "w"); $fwrite(fs, "program,cycle,IF,ID,EX,MEM,WB,stall,fwd_a,fwd_b,wb_rs1,wb_rs2,redirect,stop,kill,req,we,be\n");
    fb2 = $fopen({"boundary_", SUITE, "_rtl.csv"}, "w");   // both sides of selected connections, for the short programs only
    if (nsmall(SUITE)) $fwrite(fb2, "program,cycle,ex_valid,ex_pc,hazard_fwd_a,execute_fwd_a,hazard_fwd_b,execute_fwd_b,ex_rs1,ex_rs2,ex_result,ex_store_data,mem_valid,mem_pc,mem_rd,mem_result,mem_store_data,port_req,port_we,port_addr,port_wdata,port_be,wb_valid,wb_pc,wb_rd,wb_status,wb_data,commit_in_rd,commit_in_data,rf_we,rf_waddr,rf_wdata,trace_we,trace_rd,trace_data\n");
    while ($fscanf(fd, " P %s %d %d %d %d %d %d %h", name, ni, nd, nt, nr, nf, nc, start) == 8) begin
      programs++; rst_n = 0; k = 0; #1; f(0, 0, "pc_after_reset", ia, 0, 0); f(0, 1, "valid_after_reset", 32'(sv[3:0]), 0, 0);
      for (int i = 0; i < IW; i++) u_imem.words[i] = 0; for (int i = 0; i < words; i++) begin u_dmem.words[i] <= 0; fin[i] = 0; end #0;
      for (int i = 0; i < ni; i++) begin void'($fscanf(fd, "%d %h", a, v)); u_imem.words[a] = v; end
      regs[0] = 0; for (int i = 1; i < 32; i++) begin void'($fscanf(fd, "%h", v)); dut.u_regfile.regs_q[i] <= v; regs[i] = v; end
      for (int i = 0; i < nd; i++) begin void'($fscanf(fd, "%d %h", a, v)); u_dmem.words[a] <= v; end
      for (int i = 0; i < nt; i++) void'($fscanf(fd, "%h %h %b %h %b %h %h %b %b %h %b %h %b %h %b %h %b %h %b %h", tp[i], tw[i], ts[i], tn[i], twe[i], trd[i], td[i], tmr[i], tmw[i], ta[i], tb[i], tm[i], ka[i], xa[i], kb[i], xb[i], ki[i], xi[i], kr[i], xr[i]));
      repeat (2) @(posedge clk); @(negedge clk); rst_n = 1; if (start != 0) dut.u_pc.pc_o <= start;
      for (int c = 1; c <= nc; c++) begin
        for (int s = 0; s < 5; s++) void'($fscanf(fd, "%d", o[s])); for (int s = 0; s < 7; s++) void'($fscanf(fd, "%d", e[s])); #1; cycles++;
        // control
        f(5, 2, "redirect", 32'(turn), 32'(e[5]), c); f(5, 3, "stop", 32'(halt), 32'(e[6]), c); f(5, 2, "kill", 32'(kill), e[6] != 0 ? 7 : e[5] != 0 ? 3 : 0, c);
        if (e[5] != 0 && o[2] >= 0) begin f(5, 2, "owner_pc", dut.redirect_pc, tp[o[2]], c); f(5, 2, "target", dut.redirect_target, tn[o[2]], c); end
        if (turn) redirects++; if (halt) stops++; removed += $countones(kill & {sv[2], sv[3], sv[4]});
        // schedule
        for (int s = 1; s < 5; s++) f(0, s, "valid", 32'(sv[4-s]), 32'(o[s] != -1), c);
        f(0, 0, "fetch_pc", ia, o[0] >= 0 ? tp[o[0]] : 32'((-o[0] - 2) * 4), c); if (sv == 5'b11111) full++;
        // source
        f(4, 1, "stall", 32'(stall), 32'(e[0]), c); if (stall) stalls++;
        if (o[2] >= 0 && sv[2]) begin f(4, 2, "fwd_a", 32'(fa), 32'(e[1]), c); f(4, 2, "fwd_b", 32'(fb), 32'(e[2]), c); end
        if (o[1] >= 0 && sv[3] && e[0] == 0) begin f(4, 1, "wb_rs1", 32'(dut.wb_to_rs1), 32'(e[3]), c); f(4, 1, "wb_rs2", 32'(dut.wb_to_rs2), 32'(e[4]), c); end
        // bundle: fields of the expected instruction; of a wrong-path instruction only the PC
        if (o[1] < -1 && sv[3]) f(1, 1, "pc", dut.if_id_q.pc, 32'((-o[1] - 2) * 4), c); if (o[2] < -1 && sv[2]) f(1, 2, "pc", dut.id_ex_q.pc, 32'((-o[2] - 2) * 4), c);
        if (o[1] >= 0 && sv[3]) begin f(1, 1, "pc", dut.if_id_q.pc, tp[o[1]], c); f(1, 1, "instr", dut.if_id_q.instr, tw[o[1]], c); end
        if (o[2] >= 0 && sv[2]) begin a = o[2]; f(1, 2, "pc", dut.id_ex_q.pc, tp[a], c); f(1, 2, "instr", dut.id_ex_q.instr, tw[a], c); f(1, 2, "rd", 32'(dut.id_ex_q.rd), 32'(tw[a][11:7]), c);
          if (ka[a]) f(1, 2, "rs1", dut.ex_rs1_value, xa[a], c); if (kb[a]) f(1, 2, "rs2", dut.ex_rs2_value, xb[a], c); if (ki[a]) f(1, 2, "imm", dut.id_ex_q.imm, xi[a], c); end
        if (o[3] >= 0 && sv[1]) begin a = o[3]; f(1, 3, "pc", dut.ex_mem_q.pc, tp[a], c); f(1, 3, "instr", dut.ex_mem_q.instr, tw[a], c); f(1, 3, "rd", 32'(dut.ex_mem_q.rd), 32'(tw[a][11:7]), c);
          if (kr[a]) f(1, 3, "result", dut.ex_mem_q.result, xr[a], c); if (kb[a] && tw[a][6:0] == 7'h23) f(1, 3, "store_data", dut.ex_mem_q.store_data, xb[a], c); end
        if (o[4] >= 0 && sv[0]) begin a = o[4]; f(1, 4, "pc", dut.mem_wb_q.pc, tp[a], c); f(1, 4, "instr", dut.mem_wb_q.instr, tw[a], c); f(1, 4, "rd", 32'(dut.mem_wb_q.rd), 32'(tw[a][11:7]), c); if (twe[a]) f(1, 4, "data", dut.mem_wb_q.data, td[a], c);
          f(1, 4, "next_pc", dut.mem_wb_q.next_pc, tn[a], c); end
        // request: everything on the data port belongs to the instruction in MEM
        a = o[3]; ld = a >= 0 && (tmr[a] || tmw[a]);
        f(6, 3, "req", 32'(req), 32'(ld), c); f(6, 3, "we", 32'(mwe), 32'(ld && tmw[a]), c); f(6, 3, "addr", addr, ld ? ta[a] : 0, c); f(6, 3, "be", 32'(be), ld ? 32'(tb[a]) : 0, c); f(6, 3, "wdata", wd, ld ? tm[a] : 0, c);
        // invariant
        if (sv[0] !== 1'b1) begin f(2, 4, "rd_we", 32'(we), 0, c); f(2, 4, "store", 32'(cs), 0, c); f(2, 4, "commit_valid", 32'(cv), 0, c); end
        if (sv[1] !== 1'b1) f(2, 3, "request", 32'(req), 0, c);
        // architecture
        if (st != 0) begin
          ld = st[4] && ci[6:0] == 7'h03;
          $fwrite(fo, "%s,%0d,%h,%h,%s,%h,%b,%0d,%h,%b,%b,%h,%b,%h\n", name, k, cpc, ci, nm(st), cn, we, we ? rd : 5'd0, we ? wb : 32'd0, ld, cs, ld || cs ? ca : 32'd0, cs ? cbe : 4'd0, cs ? cd : 32'd0);
          if (k < nr) begin
            f(3, 4, "pc", cpc, tp[k], c); f(3, 4, "instruction", ci, tw[k], c); f(3, 4, "status", 32'(st), 32'(ts[k]), c); f(3, 4, "next_pc", cn, tn[k], c); f(3, 4, "rd_we", 32'(we), 32'(twe[k]), c); f(3, 4, "rd", we ? 32'(rd) : 0, 32'(trd[k]), c); f(3, 4, "rd_data", we ? wb : 0, td[k], c);
            f(3, 4, "mem_read", 32'(ld), 32'(tmr[k]), c); f(3, 4, "mem_write", 32'(cs), 32'(tmw[k]), c); f(3, 4, "mem_wstrb", cs ? 32'(cbe) : 0, 32'(tb[k]), c); f(3, 4, "mem_addr", ld || cs ? ca : 0, ta[k], c); f(3, 4, "mem_wdata", cs ? cd : 0, tm[k], c); f(3, 4, "commit_valid", 32'(cv), 32'(ts[k][4]), c);
            if (twe[k]) regs[trd[k]] = td[k];
          end
          k++; rows++;
        end
        $fwrite(fs, "%s,%0d,%h,%s,%s,%s,%s,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%03b,%b,%b,%b\n", name, c, ia, cell_pc(sv[3], dut.if_id_q.pc), cell_pc(sv[2], dut.id_ex_q.pc), cell_pc(sv[1], dut.ex_mem_q.pc), cell_pc(sv[0], dut.mem_wb_q.pc), stall, sv[2] ? fa : 2'd0, sv[2] ? fb : 2'd0, sv[3] && !stall && dut.wb_to_rs1, sv[3] && !stall && dut.wb_to_rs2, turn, halt, kill, req, mwe, be);
        if (nsmall(SUITE)) $fwrite(fb2, "%s,%0d,%b,%h,%0d,%0d,%0d,%0d,%h,%h,%h,%h,%b,%h,%0d,%h,%h,%b,%b,%h,%h,%b,%b,%h,%0d,%s,%h,%0d,%h,%b,%0d,%h,%b,%0d,%h\n", name, c, sv[2], dut.id_ex_q.pc, dut.u_hazard.fwd_a_o, dut.u_execute.fwd_a_i, dut.u_hazard.fwd_b_o, dut.u_execute.fwd_b_i, dut.ex_rs1_value, dut.ex_rs2_value, dut.ex_mem_d.result, dut.ex_mem_d.store_data,
          sv[1], dut.ex_mem_q.pc, dut.ex_mem_q.rd, dut.ex_mem_q.result, dut.ex_mem_q.store_data, req, mwe, addr, wd, be, sv[0], dut.mem_wb_q.pc, dut.mem_wb_q.rd, nm(st), dut.mem_wb_q.data, dut.u_commit.rd_i, dut.u_commit.data_i, dut.u_regfile.we_i, dut.u_regfile.waddr_i, dut.u_regfile.wdata_i, we, rd, wb);
        ld = st != 0; @(posedge clk); #1; if (ld) begin checks += 31; for (int i = 1; i < 32; i++) if (dut.u_regfile.regs_q[i] !== regs[i]) f(3, 4, "register_state", dut.u_regfile.regs_q[i], regs[i], c); end
        @(negedge clk);
      end
      f(3, 4, "commit_count", k, nr, nc);
      for (int i = 0; i < nf; i++) begin void'($fscanf(fd, "%d %h", a, v)); fin[a] = v; end
      checks += words; for (int i = 0; i < words; i++) if (u_dmem.words[i] !== fin[i]) f(3, 4, "final_memory", u_dmem.words[i], fin[i], nc);
    end
    chk(64'(programs > 0 && rows >= programs), 1, "vector file read"); $display("programs=%0d instructions=%0d cycles=%0d cycles_with_five_instructions=%0d stalls=%0d redirects=%0d stops=%0d removed=%0d", programs, rows, cycles, full, stalls, redirects, stops, removed); $fclose(fo); $fclose(fs); $fclose(fb2); finish_test();
  end
endmodule
