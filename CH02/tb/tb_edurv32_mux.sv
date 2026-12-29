module tb_edurv32_mux;
  `include "tb_common.svh"
  // Book circuit: two sources. Then four sources, and three sources (one unused encoding).
  logic [63:0] d2; logic s2; logic [31:0] y2; logic i2;
  logic [127:0] d4; logic [1:0] s4; logic [31:0] y4; logic i4;
  logic [23:0] d3; logic [1:0] s3; logic [7:0] y3; logic i3;
  edurv32_mux #(.NUM(2), .WIDTH(32)) dut2 (.data_i(d2), .sel_i(s2), .y_o(y2), .sel_illegal_o(i2));
  edurv32_mux #(.NUM(4), .WIDTH(32)) dut4 (.data_i(d4), .sel_i(s4), .y_o(y4), .sel_illegal_o(i4));
  edurv32_mux #(.NUM(3), .WIDTH(8))  dut3 (.data_i(d3), .sel_i(s3), .y_o(y3), .sel_illegal_o(i3));
  logic [31:0] w [0:3]; logic [31:0] v [0:4]; int seed = 20261229;
  initial begin
    v[0] = 0; v[1] = 32'hFFFFFFFF; v[2] = 32'hAAAAAAAA; v[3] = 32'h55555555; v[4] = 1;
    for (int k = 0; k < 205; k++) begin
      for (int j = 0; j < 4; j++) w[j] = k < 5 ? v[(k + j) % 5] : $random(seed);
      d2 = {w[1], w[0]}; d4 = {w[3], w[2], w[1], w[0]}; d3 = {w[2][7:0], w[1][7:0], w[0][7:0]};
      for (int s = 0; s < 4; s++) begin
        s2 = s[0]; s4 = s[1:0]; s3 = s[1:0]; #1;
        chk(64'({i2, y2}), 64'({1'b0, w[s % 2]}), $sformatf("2-input sel=%0d", s % 2));
        chk(64'({i4, y4}), 64'({1'b0, w[s]}), $sformatf("4-input sel=%0d", s));
        chk(64'({i3, y3}), s == 3 ? 64'h100 : 64'(w[s][7:0]), $sformatf("3-input sel=%0d {illegal,y}", s));
      end
    end
    finish_test();
  end
endmodule
