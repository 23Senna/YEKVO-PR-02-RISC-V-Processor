module tb_alu_decode_imm;
  `include "tb_common.svh"
  logic [6:0] opcode, funct7; logic [2:0] funct3; logic [3:0] code, ecode; logic is_imm, valid, illegal, eimm, ev, ei; int fd;
  edurv32_alu_decode dut (.opcode_i(opcode), .funct3_i(funct3), .funct7_i(funct7), .alu_operation_o(code), .operand_b_is_imm_o(is_imm), .valid_o(valid), .illegal_o(illegal));
  initial begin
    fd = $fopen("vec/decode_imm.txt", "r");
    while ($fscanf(fd, "%h %h %h %h %b %b %b", opcode, funct3, funct7, ecode, eimm, ev, ei) == 7) begin
      #1; chk(64'({code, is_imm, valid, illegal}), 64'({ecode, eimm, ev, ei}), $sformatf("opcode=%b funct3=%b funct7=%b {code,imm,valid,illegal}", opcode, funct3, funct7));
    end
    finish_test();
  end
endmodule
