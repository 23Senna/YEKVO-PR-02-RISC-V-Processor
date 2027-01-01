// Runs program images from instruction memory and compares every trace row with the reference. Stops at the first divergence.
// The testbench drives only clock, reset and memories. It starts with reset held over two clock edges.
module core_test #(parameter string SUITE = "directed", parameter int IW = 256, parameter int DW = 256) ();
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, mr, mw, cv, we; logic [4:0] st, rd; logic [3:0] strb; logic [31:0] ia, insn, ma, md, rdata, cpc, ci, wb;
  string name; int fd, fo, ni, nd, nc, nf, a, rows = 0, programs = 0;
  logic [31:0] v, ep, ew, en, ed, ea, em; logic [4:0] es, er; logic ewe, emr, emw; logic [3:0] eb;
  logic [31:0] regs [0:31]; logic [31:0] fin [0:DW-1]; logic [31:0] spc, sw, sd, sa, sm; logic [4:0] ss, sr; logic swe, smr, smw, scv; logic [3:0] sb;
  always #5 clk = ~clk;
  edurv32_singlecycle_core dut (.clk_i(clk), .rst_ni(rst_n), .imem_addr_o(ia), .imem_rdata_i(insn), .mem_addr_o(ma), .mem_read_o(mr), .mem_write_o(mw), .mem_wdata_o(md), .mem_wstrb_o(strb), .mem_rdata_i(rdata),
    .supported_o(st[4]), .deferred_o(st[3]), .illegal_o(st[2]), .access_misaligned_o(st[1]), .target_misaligned_o(st[0]), .commit_valid_o(cv), .commit_pc_o(cpc), .commit_insn_o(ci), .commit_rd_we_o(we), .commit_rd_addr_o(rd), .commit_rd_data_o(wb));
  edurv32_imem_model #(.WORDS(IW)) u_imem (.addr_i(ia), .rdata_o(insn));
  edurv32_dmem_model #(.WORDS(DW)) u_dmem (.clk_i(clk), .addr_i(ma), .read_i(mr), .write_i(mw), .wdata_i(md), .wstrb_i(strb), .rdata_o(rdata));
  function automatic string nm(input logic [4:0] s); return s == 5'b10000 ? "supported" : s == 5'b01000 ? "deferred" : s == 5'b00100 ? "illegal" : s == 5'b00010 ? "access_misaligned" : s == 5'b00001 ? "target_misaligned" : "none_or_several"; endfunction
  task automatic f(input string field, input logic [31:0] got, input logic [31:0] exp, input int c);
    if (errors == 0) begin if (got === exp) checks++; else chk(64'(got), 64'(exp), $sformatf("program=%s cycle=%0d pc=%h instruction=%h field=%s", name, c, ep, ew, field)); end
  endtask
  initial begin
    fd = $fopen({"vec/", SUITE, ".txt"}, "r"); fo = $fopen({"trace_", SUITE, "_rtl.csv"}, "w"); $fwrite(fo, "program,cycle,pc,instruction,status,next_pc,rd_we,rd,rd_data,mem_read,mem_write,mem_addr,mem_wstrb,mem_wdata\n");
    while (errors == 0 && $fscanf(fd, " P %s %d %d %d %d", name, ni, nd, nc, nf) == 5) begin
      programs++; rst_n = 0; #1; f("pc during reset", ia, 0, -1);
      for (int i = 0; i < IW; i++) u_imem.words[i] = 0; for (int i = 0; i < DW; i++) begin u_dmem.words[i] <= 0; fin[i] = 0; end #0;
      for (int i = 0; i < ni; i++) begin void'($fscanf(fd, "%d %h", a, v)); u_imem.words[a] = v; end
      for (int i = 1; i < 32; i++) begin void'($fscanf(fd, "%h", v)); dut.u_regfile.regs_q[i] <= v; regs[i] = v; end
      for (int i = 0; i < nd; i++) begin void'($fscanf(fd, "%d %h", a, v)); u_dmem.words[a] <= v; end
      repeat (2) @(posedge clk); @(negedge clk); rst_n = 1;
      for (int c = 0; c < nc && errors == 0; c++) begin
        void'($fscanf(fd, "%h %h %b %h %b %h %h %b %b %h %b %h", ep, ew, es, en, ewe, er, ed, emr, emw, ea, eb, em));
        #1; spc = cpc; sw = ci; ss = st; swe = we; sr = we ? rd : 5'd0; sd = we ? wb : 32'd0; smr = mr; smw = mw; sa = mr || mw ? ma : 32'd0; sb = strb; sm = mw ? md : 32'd0; scv = cv;
        f("fetch address", ia, ep, c);
        @(posedge clk); #1;
        $fwrite(fo, "%s,%0d,%h,%h,%s,%h,%b,%0d,%h,%b,%b,%h,%b,%h\n", name, c, spc, sw, nm(ss), ia, swe, sr, sd, smr, smw, sa, sb, sm);
        f("pc", spc, ep, c); f("instruction", sw, ew, c); f("status", 32'(ss), 32'(es), c); f("commit_valid", 32'(scv), 32'(es[4]), c); f("next_pc", ia, en, c); f("rd_we", 32'(swe), 32'(ewe), c); f("rd", 32'(sr), 32'(er), c); f("rd_data", sd, ed, c);
        f("mem_read", 32'(smr), 32'(emr), c); f("mem_write", 32'(smw), 32'(emw), c); f("mem_addr", sa, ea, c); f("mem_wstrb", 32'(sb), 32'(eb), c); f("mem_wdata", sm, em, c);
        if (ewe) regs[er] = ed; for (int i = 1; i < 32; i++) f("register state", dut.u_regfile.regs_q[i], regs[i], c);
        rows++; @(negedge clk);
      end
      for (int i = 0; i < nf && errors == 0; i++) begin void'($fscanf(fd, "%d %h", a, v)); fin[a] = v; end
      for (int i = 0; i < DW; i++) f($sformatf("final memory word %0d", i), u_dmem.words[i], fin[i], nc);
    end
    if (errors == 0) chk(64'(programs > 0 && rows > programs), 1, "vector file read"); $display("programs=%0d rows=%0d", programs, rows); $fclose(fo); finish_test();
  end
endmodule
module tb_smoke;    core_test #(.SUITE("smoke"), .IW(2048), .DW(4096)) t (); endmodule
module tb_directed; core_test #(.SUITE("directed")) t (); endmodule
module tb_boundary; core_test #(.SUITE("boundary")) t (); endmodule
module tb_stops;    core_test #(.SUITE("stops")) t (); endmodule
module tb_seeds;    core_test #(.SUITE("seeds")) t (); endmodule
module tb_bulk;     core_test #(.SUITE("bulk")) t (); endmodule
module tb_campaign; core_test #(.SUITE("campaign")) t (); endmodule
