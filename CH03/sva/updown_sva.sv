module edurv32_updown_sva #(parameter int unsigned WIDTH = 4) (input logic clk_i, reset_i, enable_i, up_i, input logic [WIDTH-1:0] count_o);
  a_reset: assert property (@(posedge clk_i) reset_i |=> count_o == '0);
  a_hold:  assert property (@(posedge clk_i) !reset_i && !enable_i |=> count_o == $past(count_o));
  a_under: assert property (@(posedge clk_i) !reset_i && enable_i && !up_i && count_o == '0 |=> (&count_o));
endmodule
bind edurv32_updown_counter edurv32_updown_sva #(.WIDTH(WIDTH)) u_sva (.*);
