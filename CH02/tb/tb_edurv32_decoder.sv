module tb_edurv32_decoder;
  `include "tb_common.svh"
  logic [4:0] index_i; logic enable_i; logic [31:0] onehot_o; logic [3:0] small_o; int ones;
  edurv32_decoder dut (.*);
  edurv32_decoder #(.N(2)) dut_small (.index_i(index_i[1:0]), .enable_i, .onehot_o(small_o));
  initial begin
    for (int en = 0; en < 2; en++) for (int i = 0; i < 32; i++) begin
      enable_i = en[0]; index_i = i[4:0]; #1;
      ones = 0; for (int b = 0; b < 32; b++) if (onehot_o[b] === 1'b1) ones++;
      for (int b = 0; b < 32; b++) chk(64'(onehot_o[b]), 64'(en == 1 && b == i), $sformatf("enable=%0d index=%0d output bit %0d", en, i, b));
      chk(64'(ones), 64'(en), $sformatf("enable=%0d index=%0d number of active lines", en, i));
      for (int b = 0; b < 4; b++) chk(64'(small_o[b]), 64'(en == 1 && b == i % 4), $sformatf("2-to-4 index=%0d bit %0d", i % 4, b));
    end
    finish_test();
  end
endmodule
