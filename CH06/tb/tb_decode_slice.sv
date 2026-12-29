module tb_decode_slice;
  `include "tb_common.svh"
  logic clk = 0, we = 0, is_imm, valid, illegal, eimm, ev, ei; logic [4:0] wa = 0, rd, rs1, rs2, erd, e1, e2; logic [31:0] word = 0, wd = 0, d1, d2, r, ed1, ed2, er; logic [3:0] code, ecode; int fd, fo, w, n = 0;
  always #5 clk = ~clk;
  edurv32_decode_slice dut (.clk_i(clk), .instruction_i(word), .rf_we_i(we), .rf_waddr_i(wa), .rf_wdata_i(wd), .rd_o(rd), .rs1_o(rs1), .rs2_o(rs2), .alu_operation_o(code),
    .operand_b_is_imm_o(is_imm), .valid_o(valid), .illegal_o(illegal), .rs1_data_o(d1), .rs2_data_o(d2), .result_o(r));
  initial begin
    fd = $fopen("vec/slice.txt", "r"); fo = $fopen("word_to_alu_trace.csv", "w"); $fwrite(fo, "word,rd,rs1,rs2,rs1_data,rs2_data,alu_code,result,valid,illegal\n");
    while ($fscanf(fd, "%d %d %h %h %d %d %d %h %b %b %b %h %h %h", w, wa, wd, word, erd, e1, e2, ecode, eimm, ev, ei, ed1, ed2, er) == 14) begin
      we = w[0]; @(posedge clk); #1;
      if (!we) begin
        chk(64'({rd, rs1, rs2}), 64'({erd, e1, e2}), $sformatf("word=%h {rd,rs1,rs2}", word)); chk(64'({code, is_imm, valid, illegal}), 64'({ecode, eimm, ev, ei}), $sformatf("word=%h {code,imm,valid,illegal}", word));
        chk(64'({d1, d2}), 64'({ed1, ed2}), $sformatf("word=%h {rs1 data,rs2 data}", word)); if (ev && !eimm) chk(64'(r), 64'(er), $sformatf("word=%h result", word));
        if (n < 40) $fwrite(fo, "%h,x%0d,x%0d,x%0d,%h,%h,%h,%h,%b,%b\n", word, rd, rs1, rs2, d1, d2, code, r, valid, illegal); n++;
      end
      @(negedge clk); #1;
    end
    $fclose(fo); finish_test();
  end
endmodule
