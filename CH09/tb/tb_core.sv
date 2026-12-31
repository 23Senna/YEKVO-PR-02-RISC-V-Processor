// STREAM: words come from the file. PROGRAM: words come from a memory addressed by the PC of the design.
module core_test #(parameter string NAME = "routes", parameter bit PROGRAM = 0, parameter string TRACE = "") ();
  `include "tb_common.svh"
  logic clk = 0, rst_n = 1, run = 0, b, we, taken, mis, wrote, eb, ewe, ec, go; logic [1:0] a, w, ea, ew, ef; logic [2:0] k, cls, st, ek, ecl, es; logic [3:0] y, ey; int fd, fo, n = 0; string note, file;
  logic [31:0] word = 0, fw, pc, imm, d1, d2, opa, opb, res, wb, nxt, link, epc, ei, e1, e2, eoa, eob, er, ewb, en, el, pa, after; logic [31:0] mem [0:4095]; logic [31:0] shadow [0:31]; logic [31:0] known = 1;
  always #5 clk = ~clk;
  edurv32_nonmem_core dut (.clk_i(clk), .rst_ni(rst_n), .run_i(run), .instruction_i(PROGRAM ? mem[pc[13:2]] : word), .imm_kind_o(k), .alu_operation_o(y), .alu_a_sel_o(a), .alu_b_sel_o(b), .wb_sel_o(w), .rf_we_o(we), .is_branch_o(cls[2]), .is_jal_o(cls[1]), .is_jalr_o(cls[0]),
    .supported_o(st[2]), .deferred_o(st[1]), .illegal_o(st[0]), .pc_o(pc), .imm_o(imm), .rs1_data_o(d1), .rs2_data_o(d2), .alu_a_o(opa), .alu_b_o(opb), .alu_result_o(res), .wb_data_o(wb), .next_pc_o(nxt), .link_o(link), .branch_taken_o(taken), .target_misaligned_o(mis), .rf_commit_o(wrote));
  initial begin
    shadow[0] = 0; if (PROGRAM) $readmemh({"vec/", NAME, ".hex"}, mem); #1 rst_n = 0; #1 rst_n = 1; file = {"vec/", NAME, ".txt"}; if (PROGRAM) file = {"vec/", NAME, "_trace.txt"}; fd = $fopen(file, "r");
    if (TRACE != "") begin fo = $fopen(TRACE, "w"); $fwrite(fo, "step,pc,word,instruction,status,rs1,rs2,rd,imm_kind,immediate,alu_code,a_sel,b_sel,wb_sel,rf_we,rs1_data,rs2_data,alu_result,write_back,next_pc,rd_written,pc_after_edge,rd_after_edge\n"); end
    while ($fscanf(fd, "%d %h %h %h %h %h %h %h %b %b %h %h %h %h %h %h %h %h %h %h %b %d %h %h %s", go, fw, ek, ey, ea, eb, ew, ewe, ecl, es, epc, ei, e1, e2, eoa, eob, er, ewb, en, el, ef, ec, pa, after, note) == 25) begin
      word = fw; run = go; #1; chk(64'(pc), 64'(epc), $sformatf("n=%0d pc", n)); chk(64'(PROGRAM ? mem[pc[13:2]] : word), 64'(fw), $sformatf("n=%0d pc=%h fetched word", n, pc));
      chk(64'({k, y, a, b, w}), 64'({ek, ey, ea, eb, ew}), $sformatf("n=%0d word=%h {kind,ALU,a,b,wb} control", n, fw)); chk(64'({we, cls}), 64'({ewe, ecl}), $sformatf("n=%0d word=%h {rf_we,branch,jal,jalr}", n, fw)); chk(64'(st), 64'(es), $sformatf("n=%0d word=%h {supported,deferred,illegal}", n, fw));
      chk(64'(imm), 64'(ei), $sformatf("n=%0d word=%h immediate", n, fw)); if (known[fw[19:15]]) chk(64'(d1), 64'(e1), $sformatf("n=%0d rs1 data", n)); if (known[fw[24:20]]) chk(64'(d2), 64'(e2), $sformatf("n=%0d rs2 data", n));
      if (st[2]) begin
        if ((ea == 1 || known[fw[19:15]]) && (eb || known[fw[24:20]])) begin chk(64'(opa), 64'(eoa), $sformatf("n=%0d word=%h ALU operand A", n, fw)); chk(64'(opb), 64'(eob), $sformatf("n=%0d word=%h ALU operand B", n, fw)); chk(64'(res), 64'(er), $sformatf("n=%0d word=%h ALU result", n, fw)); end
        if (ewe) chk(64'(wb), 64'(ewb), $sformatf("n=%0d word=%h value for rd", n, fw)); chk(64'(nxt), 64'(en), $sformatf("n=%0d word=%h next PC", n, fw)); chk(64'(link), 64'(el), $sformatf("n=%0d link", n)); chk(64'({taken, mis}), 64'(ef), $sformatf("n=%0d word=%h {taken,misaligned}", n, fw));
      end
      chk(64'(wrote), 64'(ec), $sformatf("n=%0d word=%h register commit", n, fw));
      if (TRACE != "" && note != "-") $fwrite(fo, "%0d,%h,%h,%s,%s,x%0d,x%0d,x%0d,%0d,%h,%0d,%0d,%0d,%0d,%b,%h,%h,%h,%h,%h,%b,", n, pc, fw, note, st[2] ? "supported" : st[1] ? "deferred" : "illegal", fw[19:15], fw[24:20], fw[11:7], k, imm, y, a, b, w, we, d1, d2, res, wb, nxt, wrote);
      @(posedge clk); #1 run = 0; if (ec) begin shadow[fw[11:7]] = fw[11:7] == 0 ? 0 : ewb; known[fw[11:7]] = 1; end
      chk(64'(pc), 64'(pa), $sformatf("n=%0d word=%h pc after the edge", n, fw)); if (known[fw[11:7]] && fw[11:7] != 0) chk(64'(dut.u_slice.u_datapath.u_regfile.regs_q[fw[11:7]]), 64'(after), $sformatf("n=%0d word=%h x%0d after the edge", n, fw, fw[11:7]));
      // complete architectural state after every instruction
      for (int i = 1; i < 32; i++) if (known[i] && dut.u_slice.u_datapath.u_regfile.regs_q[i] !== shadow[i]) chk(64'(dut.u_slice.u_datapath.u_regfile.regs_q[i]), 64'(shadow[i]), $sformatf("n=%0d word=%h state of x%0d", n, fw, i));
      if (TRACE != "" && note != "-") $fwrite(fo, "%h,%h\n", pc, fw[11:7] == 0 ? 32'b0 : dut.u_slice.u_datapath.u_regfile.regs_q[fw[11:7]]); @(negedge clk); n++;
    end
    chk(64'(n > 10), 1, "vector file read"); finish_test();
  end
endmodule
module tb_routes; core_test #(.NAME("routes"), .TRACE("route_control_trace.csv")) t (); endmodule
module tb_flow;   core_test #(.NAME("flow"), .TRACE("branch_jump_trace.csv")) t (); endmodule
module tb_mini;   core_test #(.NAME("mini"), .PROGRAM(1), .TRACE("instruction_to_state_trace.csv")) t (); endmodule
module tb_random; core_test #(.NAME("random"), .PROGRAM(1)) t (); endmodule
