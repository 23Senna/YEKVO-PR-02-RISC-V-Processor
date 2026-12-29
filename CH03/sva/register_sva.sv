module edurv32_register_sva #(parameter int unsigned WIDTH = 32) (input logic clk_i, reset_i, enable_i, input logic [WIDTH-1:0] d_i, q_o);
  a_reset:   assert property (@(posedge clk_i) reset_i |=> q_o == '0);
  a_capture: assert property (@(posedge clk_i) !reset_i && enable_i |=> q_o == $past(d_i));
  a_hold:    assert property (@(posedge clk_i) !reset_i && !enable_i |=> q_o == $past(q_o));
endmodule
bind edurv32_register edurv32_register_sva #(.WIDTH(WIDTH)) u_sva (.*);
