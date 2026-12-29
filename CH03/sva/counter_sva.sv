module edurv32_counter_sva #(parameter int unsigned WIDTH = 32) (input logic clk_i, reset_i, enable_i, input logic [WIDTH-1:0] count_o);
  a_reset: assert property (@(posedge clk_i) reset_i |=> count_o == '0);
  a_hold:  assert property (@(posedge clk_i) !reset_i && !enable_i |=> count_o == $past(count_o));
  a_wrap:  assert property (@(posedge clk_i) !reset_i && enable_i && (&count_o) |=> count_o == '0);
endmodule
bind edurv32_counter edurv32_counter_sva #(.WIDTH(WIDTH)) u_sva (.*);
