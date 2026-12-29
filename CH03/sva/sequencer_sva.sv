module edurv32_sequencer_sva (input logic clk_i, reset_i, load_enable_o, execute_enable_o, done_o, input logic [2:0] state_o);
  a_reset:   assert property (@(posedge clk_i) reset_i |=> state_o == 3'd0);
  a_onehot:  assert property (@(posedge clk_i) $onehot0({load_enable_o, execute_enable_o, done_o}));
  a_recover: assert property (@(posedge clk_i) state_o > 3'd3 |=> state_o == 3'd0);
  a_done1:   assert property (@(posedge clk_i) done_o |=> !done_o);
endmodule
bind edurv32_sequencer edurv32_sequencer_sva u_sva (.*);
