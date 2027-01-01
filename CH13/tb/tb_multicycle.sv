// Two comparisons for every clock cycle: phase and temporary registers against the schedule side of the vectors,
// and every commit against the architectural oracle. Instruction and read data are valid only when the core needs them.
module mc_test #(parameter string SUITE = "directed", parameter int IW = 256, parameter int DW = 256, parameter bit DIRTY = 0) ();
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, mr, mw, cv, we; logic [4:0] st, rd; logic [3:0] strb; logic [2:0] ph; logic [31:0] ia, insn, imem_word, ma, md, rdata, dmem_word, cpc, ci, wb;
  string name, path, seen; string letter = "FDXMC"; byte p; int fd, fo, fp, ni, nd, nc, nf, a, rows = 0, cycles = 0, programs = 0;
  logic [31:0] v, ep, ew, en, ed, ea, em, ta, tb, ti, te, tm; logic [4:0] es; logic [3:0] er, eb; logic ewe, emr, emw, ik, xk, tc; logic [4:0] er5;
  logic [31:0] regs [0:31]; logic [31:0] fin [0:DW-1]; logic [31:0] xi, xp, xa, xb, xm, xe, xd; logic xv, xc, kmm, kx;
  logic [31:0] spc, sw, sd, sa, sm; logic [4:0] ss, sr; logic swe, smr, smw, scv; logic [3:0] sb;
  always #5 clk = ~clk;
  edurv32_multicycle_core dut (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(ia), .imem_rdata_i(insn), .mem_addr_o(ma), .mem_read_o(mr), .mem_write_o(mw), .mem_wdata_o(md), .mem_wstrb_o(strb), .mem_rdata_i(rdata),
    .supported_o(st[4]), .deferred_o(st[3]), .illegal_o(st[2]), .access_misaligned_o(st[1]), .target_misaligned_o(st[0]), .commit_valid_o(cv), .commit_pc_o(cpc), .commit_insn_o(ci), .commit_rd_we_o(we), .commit_rd_addr_o(rd), .commit_rd_data_o(wb), .phase_o(ph));
  edurv32_imem_model #(.WORDS(IW)) u_imem (.addr_i(ia), .rdata_o(imem_word));
  edurv32_dmem_model #(.WORDS(DW)) u_dmem (.clk_i(clk), .addr_i(ma), .read_i(mr), .write_i(mw), .wdata_i(md), .wstrb_i(strb), .rdata_o(dmem_word));
  assign insn  = ph == 3'd0 ? imem_word : ~imem_word;      // wrong instruction outside FETCH
  assign rdata = mr ? dmem_word : 32'hBAD0BAD0;            // wrong data without a read
  function automatic string nm(input logic [4:0] s); return s == 5'b10000 ? "supported" : s == 5'b01000 ? "deferred" : s == 5'b00100 ? "illegal" : s == 5'b00010 ? "access_misaligned" : s == 5'b00001 ? "target_misaligned" : "none_or_several"; endfunction
  task automatic f(input string field, input logic [31:0] got, input logic [31:0] exp, input int i, input int c, input byte q);
    if (errors == 0) begin if (got === exp) checks++; else chk(64'(got), 64'(exp), $sformatf("program=%s instr=%0d cycle=%0d phase=%c field=%s", name, i, c, q, field)); end
  endtask
  function automatic int code(input byte q); return q == "F" ? 0 : q == "D" ? 1 : q == "X" ? 2 : q == "M" ? 3 : 4; endfunction
  initial begin
    fd = $fopen({"vec/", SUITE, ".txt"}, "r"); fo = $fopen({"trace_", SUITE, "_rtl.csv"}, "w"); $fwrite(fo, "program,cycle,pc,instruction,status,next_pc,rd_we,rd,rd_data,mem_read,mem_write,mem_addr,mem_wstrb,mem_wdata\n");
    fp = $fopen({"path_", SUITE, "_rtl.csv"}, "w"); $fwrite(fp, "program,index,phase,pc,instr_q,instr_pc_q,a_q,b_q,imm_q,exec_q,cond_q,mdr_q,rf_we,mem_read,mem_write,pc_we\n");
    while (errors == 0 && $fscanf(fd, " P %s %d %d %d %d", name, ni, nd, nc, nf) == 5) begin
      programs++; rst_n = 0; #1; f("pc", ia, 0, -1, -1, "R"); f("phase", 32'(ph), 0, -1, -1, "R"); f("valid", 32'(dut.instr_valid_q), 0, -1, -1, "R");
      for (int i = 0; i < IW; i++) u_imem.words[i] = 0; for (int i = 0; i < DW; i++) begin u_dmem.words[i] <= 0; fin[i] = 0; end #0;
      for (int i = 0; i < ni; i++) begin void'($fscanf(fd, "%d %h", a, v)); u_imem.words[a] = v; end
      for (int i = 1; i < 32; i++) begin void'($fscanf(fd, "%h", v)); dut.u_regfile.regs_q[i] <= v; regs[i] = v; end
      for (int i = 0; i < nd; i++) begin void'($fscanf(fd, "%d %h", a, v)); u_dmem.words[a] <= v; end
      xi = 0; xp = 0; xa = 0; xb = 0; xm = 0; xe = 0; xc = 0; xd = 0; kmm = 1; kx = 1;
      repeat (2) @(posedge clk); @(negedge clk); rst_n = 1;
      if (DIRTY) begin // old contents of the temporary registers must not matter
        xi = 32'h0000A023; xp = 32'h00000BAD; xa = 32'h11111111; xb = 32'h22222222; xm = 32'h33333333; xe = 32'h44444446; xc = 1; xd = 32'h55555555;
        dut.u_state.instr_q <= xi; dut.u_state.instr_pc_q <= xp; dut.u_state.a_q <= xa; dut.u_state.b_q <= xb; dut.u_state.imm_q <= xm; dut.u_state.exec_q <= xe; dut.u_state.cond_q <= xc; dut.u_state.mdr_q <= xd;
      end
      for (int i = 0; i < nc && errors == 0; i++) begin
        void'($fscanf(fd, "%h %h %b %h %b %h %h %b %b %h %b %h %s %h %h %b %h %b %h %b %h", ep, ew, es, en, ewe, er5, ed, emr, emw, ea, eb, em, path, ta, tb, ik, ti, xk, te, tc, tm));
        smr = 0; seen = "";
        for (int c = 0; c < path.len() && errors == 0; c++) begin
          p = path[c]; #1; cycles++;
          f("phase", 32'(ph), code(p), i, c, p); f("pc", ia, ep, i, c, p); f("valid", 32'(dut.instr_valid_q), 32'(c != 0), i, c, p);
          f("instr", dut.instr_q, xi, i, c, p); f("instr_pc", dut.instr_pc_q, xp, i, c, p); f("a", dut.a_q, xa, i, c, p); f("b", dut.b_q, xb, i, c, p); if (kmm) f("imm", dut.imm_q, xm, i, c, p); if (kx) f("exec", dut.exec_q, xe, i, c, p);
          f("cond", 32'(dut.cond_q), 32'(xc), i, c, p); f("mdr", dut.mdr_q, xd, i, c, p);
          f("rd_we", 32'(we), 32'(p == "C" && ewe), i, c, p); f("mem_read", 32'(mr), 32'(p == "M" && emr), i, c, p); f("mem_write", 32'(mw), 32'(p == "C" && emw), i, c, p); f("mem_wstrb", 32'(strb), p == "C" ? 32'(eb) : 0, i, c, p);
          f("commit_valid", 32'(cv), 32'(p == "C" && es[4]), i, c, p); f("status", 32'(st), p == "C" ? 32'(es) : 0, i, c, p);
          if (mr) begin smr = 1; sa = ma; end
          spc = cpc; sw = ci; ss = st; swe = we; sr = we ? rd : 5'd0; sd = we ? wb : 32'd0; smw = mw; if (mw) sa = ma; else if (!smr) sa = 0; sb = strb; sm = mw ? md : 32'd0;
          if (SUITE != "bulk") $fwrite(fp, "%s,%0d,%c,%h,%h,%h,%h,%h,%h,%h,%b,%h,%b,%b,%b,%b\n", name, i, letter[32'(ph)], ia, dut.instr_q, dut.instr_pc_q, dut.a_q, dut.b_q, dut.imm_q, dut.exec_q, dut.cond_q, dut.mdr_q, dut.rf_we, mr, mw, dut.pc_we);
          @(posedge clk); #1;
          if (p == "F") begin xi = ew; xp = ep; end if (p == "D") begin xa = ta; xb = tb; xm = ti; kmm = ik; end if (p == "X") begin xe = te; kx = xk; xc = tc; end if (p == "M" && emr) xd = tm;
          if (p == "C") begin
            $fwrite(fo, "%s,%0d,%h,%h,%s,%h,%b,%0d,%h,%b,%b,%h,%b,%h\n", name, i, spc, sw, nm(ss), ia, swe, sr, sd, smr, smw, sa, sb, sm);
            f("commit_pc", spc, ep, i, c, p); f("instruction", sw, ew, i, c, p); f("next_pc", ia, en, i, c, p); f("rd", 32'(sr), 32'(er5), i, c, p); f("rd_data", sd, ed, i, c, p); f("mem_addr", sa, ea, i, c, p); f("mem_wdata", sm, em, i, c, p);
            if (ewe) regs[er5] = ed; for (int k = 1; k < 32; k++) f("register_state", dut.u_regfile.regs_q[k], regs[k], i, c, p); rows++;
          end
          @(negedge clk);
        end
      end
      for (int i = 0; i < nf && errors == 0; i++) begin void'($fscanf(fd, "%d %h", a, v)); fin[a] = v; end
      for (int i = 0; i < DW; i++) f("final_memory", u_dmem.words[i], fin[i], nc, i, "E");
    end
    if (errors == 0) chk(64'(programs > 0 && rows >= programs), 1, "vector file read"); $display("programs=%0d instructions=%0d cycles=%0d", programs, rows, cycles); $fclose(fo); $fclose(fp); finish_test();
  end
endmodule
module tb_mc_smoke;    mc_test #(.SUITE("smoke"), .IW(2048), .DW(4096)) t (); endmodule
module tb_mc_directed; mc_test #(.SUITE("directed")) t (); endmodule
module tb_mc_boundary; mc_test #(.SUITE("boundary")) t (); endmodule
module tb_mc_stops;    mc_test #(.SUITE("stops")) t (); endmodule
module tb_mc_isa;      mc_test #(.SUITE("isa")) t (); endmodule
module tb_mc_seeds;    mc_test #(.SUITE("seeds")) t (); endmodule
module tb_mc_bulk;     mc_test #(.SUITE("bulk")) t (); endmodule
module tb_mc_campaign; mc_test #(.SUITE("campaign")) t (); endmodule
module tb_mc_dirty;    mc_test #(.SUITE("stops"), .DIRTY(1)) t (); endmodule
