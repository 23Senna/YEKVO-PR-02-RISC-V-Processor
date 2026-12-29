module edurv32_fsm3_sva (input logic clk_i, reset_i, busy_o, done_o, input logic [1:0] state_o);
  a_reset:   assert property (@(posedge clk_i) reset_i |=> state_o == 2'd0);
  a_recover: assert property (@(posedge clk_i) state_o == 2'd3 |=> state_o == 2'd0);
  a_one:     assert property (@(posedge clk_i) !(busy_o && done_o));
endmodule
bind edurv32_fsm3 edurv32_fsm3_sva u_sva (.*);
