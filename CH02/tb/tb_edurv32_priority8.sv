module tb_edurv32_priority8;
  `include "tb_common.svh"
  logic [7:0] request_i; logic [2:0] index_o; logic valid_o; int top;
  edurv32_priority8 dut (.*);
  initial begin
    for (int r = 0; r < 256; r++) begin
      request_i = r[7:0]; #1;
      top = 0; for (int q = r; q > 1; q = q / 2) top++;   // floor(log2(r)) by repeated division
      chk(64'({valid_o, index_o}), 64'((r != 0 ? 8 : 0) + top), $sformatf("request=%b {valid,index}", request_i));
    end
    finish_test();
  end
endmodule
