module tb_shift_compare;
  `include "tb_common.svh"
  logic [31:0] a, b, r, er; logic [3:0] op; logic ez, en, ec, ev, ei; int fd;
  edurv32_shift_compare dut (.a_i(a), .b_i(b), .operation_i(op), .result_o(r));
  initial begin
    fd = $fopen("vec/shift_compare.txt", "r");
    while ($fscanf(fd, "%h %h %h %h %b %b %b %b %b", op, a, b, er, ez, en, ec, ev, ei) == 9) begin
      #1 chk(64'(r), 64'(er), $sformatf("op=%h a=%h b=%h result", op, a, b));
    end
    finish_test();
  end
endmodule
