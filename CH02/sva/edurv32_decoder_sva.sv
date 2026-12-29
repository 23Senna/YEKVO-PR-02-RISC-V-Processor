module edurv32_decoder_sva #(parameter int N = 5, parameter int M = 1 << N) (
  input logic [N-1:0] index_i, input logic enable_i, input logic [M-1:0] onehot_o
);
  always_comb begin
    a_disabled_zero: assert final (enable_i || onehot_o == '0);
    a_enabled_onehot: assert final (!enable_i || $onehot(onehot_o));
  end
endmodule
bind edurv32_decoder edurv32_decoder_sva #(.N(N), .M(M)) u_sva (.*);
