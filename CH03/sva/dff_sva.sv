module edurv32_dff_sva (input logic clk_i, d_i, q_o);
  logic seen = 1'b0; always_ff @(posedge clk_i) seen <= 1'b1;
  a_capture: assert property (@(posedge clk_i) seen |-> q_o == $past(d_i));
endmodule
bind edurv32_dff edurv32_dff_sva u_sva (.*);
