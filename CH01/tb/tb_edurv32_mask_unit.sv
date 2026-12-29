module tb_edurv32_mask_unit;
  `include "tb_common.svh"
  logic [31:0] a_i, b_i, result_o, e; logic [1:0] op_i; int fd;
  edurv32_mask_unit dut (.*);
  initial begin
    fd = $fopen("vec/mask_unit.txt", "r");
    while ($fscanf(fd, "%h %h %h %h", op_i, a_i, b_i, e) == 4) begin
      #1; chk(64'(result_o), 64'(e), $sformatf("op=%0d a=%h b=%h", op_i, a_i, b_i));
    end
    finish_test();
  end
endmodule
