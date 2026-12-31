module tb_branch_compare;
  `include "tb_common.svh"
  logic [31:0] a, b; logic [2:0] f3; logic taken, illegal, et, ei; int fd, fo, n = 0;
  edurv32_branch_compare dut (.rs1_i(a), .rs2_i(b), .funct3_i(f3), .taken_o(taken), .illegal_o(illegal));
  initial begin
    fd = $fopen("vec/branch.txt", "r"); fo = $fopen("branch_table.csv", "w"); $fwrite(fo, "rs1,rs2,funct3,expected_taken,taken,expected_illegal,illegal\n");
    while ($fscanf(fd, "%h %h %b %b %b", a, b, f3, et, ei) == 5) begin
      #1; chk(64'({taken, illegal}), 64'({et, ei}), $sformatf("rs1=%h rs2=%h funct3=%b {taken,illegal}", a, b, f3));
      if (n < 512) $fwrite(fo, "%h,%h,%b,%b,%b,%b,%b\n", a, b, f3, et, taken, ei, illegal); n++;
    end
    $fclose(fo); finish_test();
  end
endmodule
