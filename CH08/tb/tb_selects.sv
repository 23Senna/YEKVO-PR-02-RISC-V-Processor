module tb_alu_a_select;
  `include "tb_common.svh"
  logic [31:0] a, p, y, e; logic [1:0] s; logic ill, ei; int fd;
  edurv32_alu_a_select dut (.rs1_data_i(a), .pc_i(p), .sel_i(s), .data_o(y), .illegal_o(ill));
  initial begin
    fd = $fopen("vec/sel_a.txt", "r"); while ($fscanf(fd, "%h %h %d %h %d", a, p, s, e, ei) == 5) begin #1; chk(64'(y), 64'(e), $sformatf("sel=%0d rs1=%h pc=%h operand A", s, a, p)); chk(64'(ill), 64'(ei), $sformatf("sel=%0d illegal", s)); end
    finish_test();
  end
endmodule
module tb_alu_b_select;
  `include "tb_common.svh"
  logic [31:0] a, i, y, e; logic s; int fd;
  edurv32_alu_b_select dut (.rs2_data_i(a), .imm_i(i), .sel_i(s), .data_o(y));
  initial begin
    fd = $fopen("vec/sel_b.txt", "r"); while ($fscanf(fd, "%h %h %d %h", a, i, s, e) == 4) begin #1; chk(64'(y), 64'(e), $sformatf("sel=%0d rs2=%h imm=%h operand B", s, a, i)); end
    finish_test();
  end
endmodule
module tb_wb_select;
  `include "tb_common.svh"
  logic [31:0] a, l, i, y, e; logic [1:0] s; logic ill, ei; int fd;
  edurv32_wb_select dut (.alu_result_i(a), .link_i(l), .imm_i(i), .sel_i(s), .data_o(y), .illegal_o(ill));
  initial begin
    fd = $fopen("vec/sel_wb.txt", "r"); while ($fscanf(fd, "%h %h %h %d %h %d", a, l, i, s, e, ei) == 6) begin #1; chk(64'(y), 64'(e), $sformatf("sel=%0d alu=%h link=%h imm=%h write-back", s, a, l, i)); chk(64'(ill), 64'(ei), $sformatf("sel=%0d illegal", s)); end
    finish_test();
  end
endmodule
