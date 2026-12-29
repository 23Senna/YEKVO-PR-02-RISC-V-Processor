module tb_edurv32_alu;
  `include "tb_common.svh"
  logic [31:0] a_i, b_i, result_o, er; logic [3:0] operation_i; logic zero_o, negative_o, carry_o, overflow_o, illegal_o, ez, en, ec, ev, ei; int fd, seen [0:15];
  edurv32_alu dut (.*);
  initial begin
    for (int i = 0; i < 16; i++) seen[i] = 0;
    fd = $fopen("vec/alu.txt", "r");
    while ($fscanf(fd, "%h %h %h %h %b %b %b %b %b", operation_i, a_i, b_i, er, ez, en, ec, ev, ei) == 9) begin
      #1; seen[operation_i]++;
      chk(64'(result_o), 64'(er), $sformatf("op=%h a=%h b=%h result", operation_i, a_i, b_i));
      chk(64'({zero_o, negative_o, carry_o, overflow_o, illegal_o}), 64'({ez, en, ec, ev, ei}), $sformatf("op=%h a=%h b=%h {zero,negative,carry,overflow,illegal}", operation_i, a_i, b_i));
    end
    for (int i = 0; i < 16; i++) chk(64'(seen[i] >= 200), 1, $sformatf("operation %h exercised at least 200 times", i));
    finish_test();
  end
endmodule
