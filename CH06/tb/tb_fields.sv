module tb_fields;
  `include "tb_common.svh"
  logic [31:0] word; logic [6:0] op, f7, eop, ef7; logic [4:0] rd, rs1, rs2, erd, e1, e2; logic [2:0] f3, ef3; int fd;
  edurv32_instruction_fields dut (.instruction_i(word), .opcode_o(op), .rd_o(rd), .funct3_o(f3), .rs1_o(rs1), .rs2_o(rs2), .funct7_o(f7));
  initial begin
    fd = $fopen("vec/fields.txt", "r");
    while ($fscanf(fd, "%h %h %d %h %d %d %h", word, eop, erd, ef3, e1, e2, ef7) == 7) begin
      #1; chk(64'(op), 64'(eop), $sformatf("word=%h opcode", word)); chk(64'(rd), 64'(erd), $sformatf("word=%h rd", word)); chk(64'(f3), 64'(ef3), $sformatf("word=%h funct3", word));
      chk(64'(rs1), 64'(e1), $sformatf("word=%h rs1", word)); chk(64'(rs2), 64'(e2), $sformatf("word=%h rs2", word)); chk(64'(f7), 64'(ef7), $sformatf("word=%h funct7", word));
    end
    finish_test();
  end
endmodule
