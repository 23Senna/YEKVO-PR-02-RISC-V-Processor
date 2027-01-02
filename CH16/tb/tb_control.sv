// Six separate checkers, each reports its own first difference:
// control = redirect, owner, target, stop and removal, against authority.py; schedule = valid bit of every stage and fetch address; source = stall and operand source;
// bundle = fields of the expected instruction; invariant = no effect from an empty or removed slot; architecture = commits in order against the oracle.
// Wrong-path instructions are really fetched. Their expected PC comes from the vector (-2 - word address). An empty slot carries addi x31,x31,1.
module tb_control;
  localparam int IW = 2048, DW = 4096;
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, fv = 0, mr, mw, cv, we; logic [4:0] st, rd, sv; logic [3:0] strb; logic [31:0] ia, insn, imem_word, ra, wa, md, rdata, cpc, ci, cn, wb;
  string SUITE, name; int words; int fd, fo, fs, ni, nd, nt, nf, nc, a, k, programs = 0, rows = 0, cycles = 0, full = 0, stalls = 0, o [0:4], e [0:7], removed = 0, redirects = 0, stops = 0; logic turn, halt; logic [2:0] kill; logic [31:0] opc, tgt; bit seen [0:5]; logic stall, sld; logic [1:0] fa, fb; logic [31:0] v, start;
  logic [31:0] tp [0:1023], tw [0:1023], tn [0:1023], td [0:1023], ta [0:1023], tm [0:1023], xa [0:1023], xb [0:1023], xi [0:1023], xr [0:1023]; logic [4:0] ts [0:1023], trd [0:1023]; logic [3:0] tb [0:1023]; logic twe [0:1023], tmr [0:1023], tmw [0:1023], ka [0:1023], kb [0:1023], ki [0:1023], kr [0:1023];
  logic [31:0] regs [0:31], fin [0:DW-1], rq [$], smra; logic smr; string stage [0:4];
  always #5 clk = ~clk;
  edurv32_control_core dut (.clk_i(clk), .rst_ni(rst_n), .fetch_valid_i(fv), .imem_addr_o(ia), .imem_rdata_i(insn), .dmem_raddr_o(ra), .dmem_read_o(mr), .dmem_rdata_i(rdata), .dmem_waddr_o(wa), .dmem_write_o(mw), .dmem_wdata_o(md), .dmem_wstrb_o(strb),
    .supported_o(st[4]), .deferred_o(st[3]), .illegal_o(st[2]), .access_misaligned_o(st[1]), .target_misaligned_o(st[0]), .commit_valid_o(cv), .commit_pc_o(cpc), .commit_insn_o(ci), .commit_next_pc_o(cn), .commit_rd_we_o(we), .commit_rd_addr_o(rd), .commit_rd_data_o(wb), .stage_valid_o(sv), .stall_o(stall), .fwd_a_o(fa), .fwd_b_o(fb), .store_fwd_o(sld), .redirect_o(turn), .redirect_pc_o(opc), .redirect_target_o(tgt), .stop_o(halt), .kill_o(kill));
  edurv32_imem_model #(.WORDS(IW)) u_imem (.addr_i(ia), .rdata_o(imem_word));
  edurv32_dmem_1r1w_model #(.WORDS(DW)) u_dmem (.clk_i(clk), .raddr_i(ra), .read_i(mr), .rdata_o(rdata), .waddr_i(wa), .write_i(mw), .wdata_i(md), .wstrb_i(strb));
  assign insn = fv ? imem_word : 32'h001F8F93;
  function automatic string nm(input logic [4:0] s); return s == 5'b10000 ? "supported" : s == 5'b01000 ? "deferred" : s == 5'b00100 ? "illegal" : s == 5'b00010 ? "access_misaligned" : s == 5'b00001 ? "target_misaligned" : "none_or_several"; endfunction
  function automatic string cname(input int c); return c == 0 ? "schedule" : c == 1 ? "bundle" : c == 2 ? "invariant" : c == 3 ? "architecture" : c == 4 ? "source" : "control"; endfunction
  task automatic f(input int c, input int s, input string field, input logic [31:0] got, input logic [31:0] exp, input int cyc);
    checks++; if (got !== exp) begin errors++; if (!seen[c]) begin seen[c] = 1; $display("MISMATCH t=%0t checker=%s program=%s cycle=%0d stage=%s field=%s expected=%0h actual=%0h", $time, cname(c), name, cyc, stage[s], field, exp, got); end end
  endtask
  function automatic string cell_pc(input logic val, input logic [31:0] p); return val ? $sformatf("%h", p) : "-"; endfunction
  initial begin
    stage[0] = "IF"; stage[1] = "ID"; stage[2] = "EX"; stage[3] = "MEM"; stage[4] = "WB"; for (int i = 0; i < 6; i++) seen[i] = 0;
    if (!$value$plusargs("SUITE=%s", SUITE)) SUITE = "directed"; words = SUITE == "old_far" ? DW : 256;
    fd = $fopen({"vec/", SUITE, ".txt"}, "r"); fo = $fopen({"trace_", SUITE, "_rtl.csv"}, "w"); $fwrite(fo, "program,cycle,pc,instruction,status,next_pc,rd_we,rd,rd_data,mem_read,mem_write,mem_addr,mem_wstrb,mem_wdata\n");
    fs = $fopen({"stages_", SUITE, "_rtl.csv"}, "w"); $fwrite(fs, "program,cycle,IF,ID,EX,MEM,WB,stall,fwd_a,fwd_b,wb_rs1,wb_rs2,store_to_load,redirect,stop,kill\n");
    while ($fscanf(fd, " P %s %d %d %d %d %d %h", name, ni, nd, nt, nf, nc, start) == 7) begin
      programs++; rst_n = 0; fv = 0; k = 0; while (rq.size() > 0) void'(rq.pop_front()); #1; f(0, 0, "pc_after_reset", ia, 0, 0); f(0, 1, "valid_after_reset", 32'(sv), 0, 0);
      for (int i = 0; i < (words == DW || SUITE == "golden" || SUITE == "campaign" ? IW : SUITE == "flow" || SUITE == "flow_gaps" ? 512 : 256); i++) u_imem.words[i] = 0; for (int i = 0; i < words; i++) begin u_dmem.words[i] <= 0; fin[i] = 0; end #0;
      for (int i = 0; i < ni; i++) begin void'($fscanf(fd, "%d %h", a, v)); u_imem.words[a] = v; end
      regs[0] = 0; for (int i = 1; i < 32; i++) begin void'($fscanf(fd, "%h", v)); dut.u_regfile.regs_q[i] <= v; regs[i] = v; end
      for (int i = 0; i < nd; i++) begin void'($fscanf(fd, "%d %h", a, v)); u_dmem.words[a] <= v; end
      for (int i = 0; i < nt; i++) void'($fscanf(fd, "%h %h %b %h %b %h %h %b %b %h %b %h %b %h %b %h %b %h %b %h", tp[i], tw[i], ts[i], tn[i], twe[i], trd[i], td[i], tmr[i], tmw[i], ta[i], tb[i], tm[i], ka[i], xa[i], kb[i], xb[i], ki[i], xi[i], kr[i], xr[i]));
      repeat (2) @(posedge clk); @(negedge clk); rst_n = 1; if (start != 0) dut.u_pc.pc_o <= start;
      for (int c = 1; c <= nc; c++) begin
        for (int s = 0; s < 5; s++) void'($fscanf(fd, "%d", o[s])); for (int s = 0; s < 8; s++) void'($fscanf(fd, "%d", e[s])); fv = o[0] != -1; #1; cycles++;
        // control
        f(5, 2, "redirect", 32'(turn), 32'(e[6]), c); f(5, 3, "stop", 32'(halt), 32'(e[7]), c); f(5, 2, "kill", 32'(kill), e[7] != 0 ? 7 : e[6] != 0 ? 3 : 0, c);
        if (e[6] != 0 && o[2] >= 0) begin f(5, 2, "owner_pc", opc, tp[o[2]], c); f(5, 2, "target", tgt, tn[o[2]], c); end
        if (turn) redirects++; if (halt) stops++; removed += $countones(kill & {sv[2], sv[3], sv[4]});
        // schedule
        for (int s = 1; s < 5; s++) f(0, s, "valid", 32'(sv[4-s]), 32'(o[s] != -1), c);
        if (o[0] != -1) f(0, 0, "fetch_pc", ia, o[0] >= 0 ? tp[o[0]] : 32'((-o[0] - 2) * 4), c); if (sv == 5'b11111) full++;
        // source
        f(4, 1, "stall", 32'(stall), 32'(e[0]), c); if (stall) stalls++;
        if (o[2] >= 0 && sv[2]) begin f(4, 2, "fwd_a", 32'(fa), 32'(e[1]), c); f(4, 2, "fwd_b", 32'(fb), 32'(e[2]), c); end
        if (o[1] >= 0 && sv[3] && e[0] == 0) begin f(4, 1, "wb_rs1", 32'(dut.wb_to_rs1), 32'(e[3]), c); f(4, 1, "wb_rs2", 32'(dut.wb_to_rs2), 32'(e[4]), c); end
        if (o[3] >= 0 && sv[1]) f(4, 3, "store_to_load", 32'(sld), 32'(e[5]), c);
        // bundle: fields of the expected instruction; of a wrong-path instruction only the PC
        if (o[1] < -1 && sv[3]) f(1, 1, "pc", dut.if_id_q.pc, 32'((-o[1] - 2) * 4), c); if (o[2] < -1 && sv[2]) f(1, 2, "pc", dut.id_ex_q.pc, 32'((-o[2] - 2) * 4), c);
        if (o[1] >= 0 && sv[3]) begin f(1, 1, "pc", dut.if_id_q.pc, tp[o[1]], c); f(1, 1, "instr", dut.if_id_q.instr, tw[o[1]], c); end
        if (o[2] >= 0 && sv[2]) begin a = o[2]; f(1, 2, "pc", dut.id_ex_q.pc, tp[a], c); f(1, 2, "instr", dut.id_ex_q.instr, tw[a], c); f(1, 2, "rd", 32'(dut.id_ex_q.rd), 32'(tw[a][11:7]), c);
          if (ka[a]) f(1, 2, "rs1", dut.ex_rs1_value, xa[a], c); if (kb[a]) f(1, 2, "rs2", dut.ex_rs2_value, xb[a], c); if (ki[a]) f(1, 2, "imm", dut.id_ex_q.imm, xi[a], c); end
        if (o[3] >= 0 && sv[1]) begin a = o[3]; f(1, 3, "pc", dut.ex_mem_q.pc, tp[a], c); f(1, 3, "instr", dut.ex_mem_q.instr, tw[a], c); f(1, 3, "rd", 32'(dut.ex_mem_q.rd), 32'(tw[a][11:7]), c);
          if (kr[a]) f(1, 3, "result", dut.ex_mem_q.result, xr[a], c); if (kb[a] && tw[a][6:0] == 7'h23) f(1, 3, "store_data", dut.ex_mem_q.store_data, xb[a], c); end
        if (o[4] >= 0 && sv[0]) begin a = o[4]; f(1, 4, "pc", dut.mem_wb_q.pc, tp[a], c); f(1, 4, "instr", dut.mem_wb_q.instr, tw[a], c); f(1, 4, "rd", 32'(dut.mem_wb_q.rd), 32'(tw[a][11:7]), c); if (twe[a]) f(1, 4, "data", dut.mem_wb_q.data, td[a], c);
          if (tmw[a]) begin f(1, 4, "store_addr", dut.mem_wb_q.store_addr, ta[a], c); f(1, 4, "store_data", dut.mem_wb_q.store_data, tm[a], c); f(1, 4, "store_strobe", 32'(dut.mem_wb_q.store_strobe), 32'(tb[a]), c); end f(1, 4, "next_pc", dut.mem_wb_q.next_pc, tn[a], c); end
        // invariant
        if (sv[0] !== 1'b1) begin f(2, 4, "rd_we", 32'(we), 0, c); f(2, 4, "mem_write", 32'(mw), 0, c); f(2, 4, "commit_valid", 32'(cv), 0, c); end
        if (sv[1] !== 1'b1) f(2, 3, "mem_read", 32'(mr), 0, c);
        if (mr) rq.push_back(ra);
        // architecture
        if (st != 0) begin
          smr = ci[6:0] == 7'h03 && rq.size() > 0; smra = smr ? rq.pop_front() : 32'd0; if (mw) smra = wa;
          $fwrite(fo, "%s,%0d,%h,%h,%s,%h,%b,%0d,%h,%b,%b,%h,%b,%h\n", name, k, cpc, ci, nm(st), cn, we, we ? rd : 5'd0, we ? wb : 32'd0, smr, mw, smra, strb, mw ? md : 32'd0);
          if (k < nt) begin
            f(3, 4, "pc", cpc, tp[k], c); f(3, 4, "instruction", ci, tw[k], c); f(3, 4, "status", 32'(st), 32'(ts[k]), c); f(3, 4, "next_pc", cn, tn[k], c); f(3, 4, "rd_we", 32'(we), 32'(twe[k]), c); f(3, 4, "rd", we ? 32'(rd) : 0, 32'(trd[k]), c); f(3, 4, "rd_data", we ? wb : 0, td[k], c);
            f(3, 4, "mem_read", 32'(smr), 32'(tmr[k]), c); f(3, 4, "mem_write", 32'(mw), 32'(tmw[k]), c); f(3, 4, "mem_wstrb", 32'(strb), 32'(tb[k]), c); f(3, 4, "mem_addr", smra, ta[k], c); f(3, 4, "mem_wdata", mw ? md : 0, tm[k], c); f(3, 4, "commit_valid", 32'(cv), 32'(ts[k][4]), c);
            if (twe[k]) regs[trd[k]] = td[k];
          end
          k++; rows++;
        end
        $fwrite(fs, "%s,%0d,%s,%s,%s,%s,%s,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%03b\n", name, c, cell_pc(fv, ia), cell_pc(sv[3], dut.if_id_q.pc), cell_pc(sv[2], dut.id_ex_q.pc), cell_pc(sv[1], dut.ex_mem_q.pc), cell_pc(sv[0], dut.mem_wb_q.pc), stall, sv[2] ? fa : 2'd0, sv[2] ? fb : 2'd0, sv[3] && !stall && dut.wb_to_rs1, sv[3] && !stall && dut.wb_to_rs2, sld, turn, halt, kill);
        @(posedge clk); #1; if (st != 0 || o[4] != -1) if (k > 0) begin checks += 31; for (int i = 1; i < 32; i++) if (dut.u_regfile.regs_q[i] !== regs[i]) f(3, 4, "register_state", dut.u_regfile.regs_q[i], regs[i], c); end
        @(negedge clk);
      end
      fv = 0; f(3, 4, "commit_count", k, nt, nc); f(3, 3, "reads_without_commit", rq.size(), 0, nc);
      for (int i = 0; i < nf; i++) begin void'($fscanf(fd, "%d %h", a, v)); fin[a] = v; end
      checks += words; for (int i = 0; i < words; i++) if (u_dmem.words[i] !== fin[i]) f(3, 4, "final_memory", u_dmem.words[i], fin[i], nc);
    end
    chk(64'(programs > 0 && rows >= programs), 1, "vector file read"); $display("programs=%0d instructions=%0d cycles=%0d cycles_with_five_instructions=%0d stalls=%0d redirects=%0d stops=%0d removed=%0d", programs, rows, cycles, full, stalls, redirects, stops, removed); $fclose(fo); $fclose(fs); finish_test();
  end
endmodule
