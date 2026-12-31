module tb_datapath;
  `include "tb_common.svh"
  logic clk = 0, we = 0, b, ill, ei, z, n, c, v; logic [1:0] a, w; logic [3:0] op, ef; logic [4:0] a1, a2, rd, x1; int fd, fo, k = 0; string note;
  logic [31:0] pc, imm, d1, d2, opa, opb, y, wb, e1, e2, ea, eb, ey, ew, after; logic [31:0] last [0:31];
  always #5 clk = ~clk;
  edurv32_single_cycle_datapath dut (.clk_i(clk), .pc_i(pc), .rs1_addr_i(a1), .rs2_addr_i(a2), .rd_addr_i(rd), .imm_i(imm), .alu_operation_i(op), .alu_a_sel_i(a), .alu_b_sel_i(b), .wb_sel_i(w), .rf_we_i(we), .rs1_data_o(d1), .rs2_data_o(d2),
    .alu_a_o(opa), .alu_b_o(opb), .alu_result_o(y), .wb_data_o(wb), .alu_zero_o(z), .alu_negative_o(n), .alu_carry_o(c), .alu_overflow_o(v), .illegal_o(ill));
  initial begin
    fd = $fopen("vec/datapath.txt", "r"); fo = $fopen("route_trace.csv", "w"); $fwrite(fo, "route,pc,rs1_data,rs2_data,immediate,alu_a,alu_b,alu_result,write_back,illegal,rd,rd_after_edge\n");
    while ($fscanf(fd, "%h %d %d %d %h %h %d %d %d %d %h %h %h %h %h %h %b %d %h %s", pc, a1, a2, rd, imm, op, a, b, w, we, e1, e2, ea, eb, ey, ew, ef, ei, after, note) == 20) begin
      #1; chk(64'(d1), 64'(e1), $sformatf("n=%0d rs1=x%0d data", k, a1)); chk(64'(d2), 64'(e2), $sformatf("n=%0d rs2=x%0d data", k, a2)); chk(64'(opa), 64'(ea), $sformatf("n=%0d a_sel=%0d operand A", k, a)); chk(64'(opb), 64'(eb), $sformatf("n=%0d b_sel=%0d operand B", k, b));
      chk(64'(y), 64'(ey), $sformatf("n=%0d op=%h ALU result", k, op)); chk(64'({z, n, c, v}), 64'(ef), $sformatf("n=%0d op=%h flags", k, op)); chk(64'(wb), 64'(ew), $sformatf("n=%0d wb_sel=%0d write-back", k, w)); chk(64'(ill), 64'(ei), $sformatf("n=%0d a_sel=%0d wb_sel=%0d op=%h illegal", k, a, w, op));
      if (note != "-") $fwrite(fo, "%s,%h,%h,%h,%h,%h,%h,%h,%h,%b,x%0d,", note, pc, d1, d2, imm, opa, opb, y, wb, ill, rd);
      @(posedge clk); #1 we = 0; x1 = a1; a1 = rd; #1 chk(64'(d1), 64'(after), $sformatf("n=%0d we and illegal=%b: x%0d after the edge", k, ei, rd)); if (note != "-") $fwrite(fo, "%h\n", d1); a1 = x1; @(negedge clk); k++;
    end
    $readmemh("vec/datapath_final.txt", last); for (int i = 0; i < 32; i++) begin a1 = 5'(i); #1 chk(64'(d1), 64'(last[i]), $sformatf("final x%0d", i)); end
    $fclose(fo); finish_test();
  end
endmodule
