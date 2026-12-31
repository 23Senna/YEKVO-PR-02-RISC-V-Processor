module tb_control_unit;
  `include "tb_common.svh"
  logic [6:0] op; logic [2:0] f3, k, ek; logic [3:0] d, y, ey; logic v, i, b, we, eb, ewe; logic [1:0] a, w, ea, ew; logic [2:0] cls, st, ec, es; int fd;
  edurv32_control_unit dut (.opcode_i(op), .funct3_i(f3), .alu_dec_operation_i(d), .alu_dec_valid_i(v), .alu_dec_illegal_i(i), .imm_kind_o(k), .alu_operation_o(y), .alu_a_sel_o(a), .alu_b_sel_o(b), .wb_sel_o(w), .rf_we_o(we),
    .is_branch_o(cls[2]), .is_jal_o(cls[1]), .is_jalr_o(cls[0]), .supported_o(st[2]), .deferred_o(st[1]), .illegal_o(st[0]));
  initial begin
    fd = $fopen("vec/control_all.txt", "r");
    while ($fscanf(fd, "%h %d %h %d %d %h %h %h %h %h %h %b %b", op, f3, d, v, i, ek, ey, ea, eb, ew, ewe, ec, es) == 13) begin
      #1; chk(64'(k), 64'(ek), $sformatf("opcode=%b f3=%b immediate kind", op, f3)); chk(64'(y), 64'(ey), $sformatf("opcode=%b f3=%b dec=%h ALU code", op, f3, d)); chk(64'(a), 64'(ea), $sformatf("opcode=%b a_sel", op)); chk(64'(b), 64'(eb), $sformatf("opcode=%b b_sel", op));
      chk(64'(w), 64'(ew), $sformatf("opcode=%b f3=%b wb_sel", op, f3)); chk(64'(we), 64'(ewe), $sformatf("opcode=%b f3=%b rf_we", op, f3)); chk(64'(cls), 64'(ec), $sformatf("opcode=%b f3=%b {branch,jal,jalr}", op, f3)); chk(64'(st), 64'(es), $sformatf("opcode=%b f3=%b {supported,deferred,illegal}", op, f3));
    end
    finish_test();
  end
endmodule
// Drives every opcode, funct3 and funct7 through the real decoder. The assertions judge the control unit.
module tb_control_status;
  `include "tb_common.svh"
  logic [16:0] n; logic [3:0] d; logic v, i; logic [2:0] st; int count [0:2] = '{0, 0, 0};
  edurv32_alu_decode dec (.opcode_i(n[6:0]), .funct3_i(n[9:7]), .funct7_i(n[16:10]), .alu_operation_o(d), .operand_b_is_imm_o(), .valid_o(v), .illegal_o(i));
  edurv32_control_unit dut (.opcode_i(n[6:0]), .funct3_i(n[9:7]), .alu_dec_operation_i(d), .alu_dec_valid_i(v), .alu_dec_illegal_i(i), .imm_kind_o(), .alu_operation_o(), .alu_a_sel_o(), .alu_b_sel_o(), .wb_sel_o(), .rf_we_o(), .is_branch_o(), .is_jal_o(), .is_jalr_o(), .supported_o(st[2]), .deferred_o(st[1]), .illegal_o(st[0]));
  initial begin
    for (int j = 0; j < 131072; j++) begin n = 17'(j); #1 chk(64'(^st === 1'bx), 0, "unknown status"); for (int q = 0; q < 3; q++) count[q] += int'(st[q]); end
    $display("supported=%0d deferred=%0d illegal=%0d of 131072", count[2], count[1], count[0]); finish_test();
  end
endmodule
