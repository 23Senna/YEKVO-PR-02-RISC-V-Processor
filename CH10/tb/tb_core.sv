// STREAM: words come from the file. PROGRAM: words come from an instruction memory addressed by the PC of the design.
module core_test #(parameter string NAME = "matrix", parameter bit PROGRAM = 0, parameter string TRACE = "") ();
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, run = 0, re, we, taken, tmis, amis, loadc, wrote, go, nonmem, em; logic [3:0] st, es, strb, ew; logic [1:0] er, ec; int fd, fo, n = 0; string note;
  logic [31:0] word = 0, fw, ma, md, mr, pc, imm, d1, d2, alu, ld, wb, nxt, epc, ea, ed, err, el, ewb, e1, e2, ei, ealu, en, pa, after; logic [31:0] im [0:31]; logic [31:0] fin [0:1023]; logic [31:0] shadow [0:31]; logic [31:0] known = 1;
  always #5 clk = ~clk;
  edurv32_mem_core dut (.clk_i(clk), .rst_ni(rst_n), .run_i(run), .instruction_i(PROGRAM ? im[pc[6:2]] : word), .mem_rdata_i(mr), .mem_addr_o(ma), .mem_read_o(re), .mem_write_o(we), .mem_wdata_o(md), .mem_wstrb_o(strb), .pc_o(pc), .imm_o(imm), .rs1_data_o(d1), .rs2_data_o(d2),
    .alu_result_o(alu), .load_data_o(ld), .wb_data_o(wb), .next_pc_o(nxt), .branch_taken_o(taken), .target_misaligned_o(tmis), .access_misaligned_o(amis), .supported_o(st[3]), .deferred_o(st[2]), .illegal_o(st[1]), .load_commit_o(loadc), .rf_commit_o(wrote));
  assign st[0] = amis;
  edurv32_teaching_memory u_mem (.clk_i(clk), .addr_i(ma), .read_i(re), .write_i(we), .wdata_i(md), .wstrb_i(strb), .rdata_o(mr));
  initial begin
    shadow[0] = 0; $readmemh({"vec/", NAME, "_mem.hex"}, u_mem.mem_q); $readmemh({"vec/", NAME, "_final.hex"}, fin); if (PROGRAM) $readmemh({"vec/", NAME, ".hex"}, im); #1 rst_n = 0; #1 rst_n = 1; fd = $fopen({"vec/", NAME, ".txt"}, "r");
    if (TRACE != "") begin fo = $fopen(TRACE, "w"); $fwrite(fo, "step,pc,word,instruction,status,funct3,rs1,rs2,rd,immediate,effective_address,aligned,port_address,read,write,write_data,strobes,read_data,load_data,rd_written,pc_after_edge,rd_after_edge,memory_word_after_edge\n"); end
    while ($fscanf(fd, "%d %h %h %b %b %h %h %h %h %h %h %b %h %h %h %h %h %d %d %h %h %s", go, fw, epc, es, er, ea, ed, ew, err, el, ewb, ec, e1, e2, ei, ealu, en, nonmem, em, pa, after, note) == 22) begin
      word = fw; run = go; #1; chk(64'(pc), 64'(epc), $sformatf("n=%0d pc", n)); if (PROGRAM) chk(64'(im[pc[6:2]]), 64'(fw), $sformatf("n=%0d fetched word", n));
      chk(64'(st), 64'(es), $sformatf("n=%0d word=%h {supported,deferred,illegal,misaligned}", n, fw)); chk(64'({re, we}), 64'(er), $sformatf("n=%0d word=%h {read,write}", n, fw)); chk(64'(strb), 64'(ew), $sformatf("n=%0d word=%h strobes", n, fw)); chk(64'(wrote), 64'(ec[0]), $sformatf("n=%0d word=%h register commit", n, fw));
      if (known[fw[19:15]]) chk(64'(d1), 64'(e1), $sformatf("n=%0d rs1 data", n)); if (known[fw[24:20]]) chk(64'(d2), 64'(e2), $sformatf("n=%0d rs2 data", n));
      if (!nonmem) begin chk(64'(imm), 64'(ei), $sformatf("n=%0d word=%h immediate", n, fw)); chk(64'(alu), 64'(ealu), $sformatf("n=%0d word=%h effective address", n, fw)); chk(64'(ma), 64'(ea), $sformatf("n=%0d word=%h port address", n, fw)); end
      if (er[1]) begin chk(64'(mr), 64'(err), $sformatf("n=%0d word=%h memory word read", n, fw)); chk(64'(ld), 64'(el), $sformatf("n=%0d word=%h address=%h load data", n, fw, ealu)); chk(64'(loadc), 1, $sformatf("n=%0d load commit", n)); end
      if (er[0]) chk(64'(md), 64'(ed), $sformatf("n=%0d word=%h address=%h write data", n, fw, ealu)); if (ec[0]) chk(64'(wb), 64'(ewb), $sformatf("n=%0d word=%h value for rd", n, fw)); if (es[3]) begin chk(64'(nxt), 64'(en), $sformatf("n=%0d word=%h next PC", n, fw)); chk(64'(tmis), 64'(em), $sformatf("n=%0d word=%h misaligned target", n, fw)); end
      if (TRACE != "" && note != "-") $fwrite(fo, "%0d,%h,%h,%s,%s,%b,x%0d,x%0d,x%0d,%h,%h,%b,%h,%b,%b,%h,%b,%h,%h,%b,", n, pc, fw, note, st[3] ? "supported" : st[2] ? "deferred" : st[1] ? "illegal" : "misaligned", fw[14:12], fw[19:15], fw[24:20], fw[11:7], imm, alu, !amis, ma, re, we, md, strb, mr, ld, wrote);
      @(posedge clk); #1 run = 0; if (ec[0]) begin shadow[fw[11:7]] = fw[11:7] == 0 ? 0 : ewb; known[fw[11:7]] = 1; end
      chk(64'(pc), 64'(pa), $sformatf("n=%0d word=%h pc after the edge", n, fw)); if (known[fw[11:7]] && fw[11:7] != 0) chk(64'(dut.u_regfile.regs_q[fw[11:7]]), 64'(after), $sformatf("n=%0d word=%h x%0d after the edge", n, fw, fw[11:7]));
      for (int i = 1; i < 32; i++) if (known[i] && dut.u_regfile.regs_q[i] !== shadow[i]) chk(64'(dut.u_regfile.regs_q[i]), 64'(shadow[i]), $sformatf("n=%0d word=%h state of x%0d", n, fw, i));
      if (TRACE != "" && note != "-") $fwrite(fo, "%h,%h,%h\n", pc, fw[11:7] == 0 ? 32'b0 : dut.u_regfile.regs_q[fw[11:7]], u_mem.mem_q[ealu[11:2]]); @(negedge clk); n++;
    end
    for (int i = 0; i < 1024; i++) chk(64'(u_mem.mem_q[i]), 64'(fin[i]), $sformatf("final memory word %0d", i));
    chk(64'(n > 10), 1, "vector file read"); finish_test();
  end
endmodule
module tb_matrix;   core_test #(.NAME("matrix"), .TRACE("load_store_trace.csv")) t (); endmodule
module tb_random;   core_test #(.NAME("random")) t (); endmodule
module tb_chapter9; core_test #(.NAME("chapter9")) t (); endmodule
module tb_mini;     core_test #(.NAME("mini"), .PROGRAM(1), .TRACE("memory_program_trace.csv")) t (); endmodule
