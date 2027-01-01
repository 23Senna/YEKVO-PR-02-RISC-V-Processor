module edurv32_pipe_reg_sva #(parameter int W = 32) (input logic clk_i, rst_ni, en_i, valid_i, valid_o, input logic [W-1:0] payload_i, payload_o);
  default disable iff (!rst_ni);
  a_hold:   assert property (@(posedge clk_i) !en_i |=> $stable(valid_o) && $stable(payload_o));
  a_update: assert property (@(posedge clk_i) en_i |=> valid_o == $past(valid_i) && payload_o == $past(payload_i));
  a_reset:  assert property (@(posedge clk_i) disable iff (1'b0) !rst_ni |-> !valid_o);
endmodule
bind edurv32_pipe_reg edurv32_pipe_reg_sva #(.W(W)) u_sva (.*);
