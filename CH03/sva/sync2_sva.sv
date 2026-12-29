module edurv32_sync2_sva (input logic clk_i, reset_i, async_i, sync_o);
  a_latency: assert property (@(posedge clk_i) disable iff (reset_i) !reset_i ##1 !reset_i ##1 1'b1 |-> sync_o == $past(async_i, 2));
endmodule
bind edurv32_sync2 edurv32_sync2_sva u_sva (.*);
