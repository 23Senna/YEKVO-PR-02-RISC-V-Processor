module edurv32_pc_sva (input logic clk_i, rst_ni, input logic [31:0] next_pc_i, pc_o);
  // valid is cleared by a reset pulse of any length, also one that falls between two rising edges
  logic valid; always_ff @(posedge clk_i or negedge rst_ni) if (!rst_ni) valid <= 1'b0; else valid <= 1'b1;
  a_reset_zero: assert property (@(posedge clk_i) !rst_ni |-> pc_o == 32'b0);
  a_accept:     assert property (@(posedge clk_i) rst_ni && valid |-> pc_o == $past(next_pc_i));
endmodule
bind edurv32_pc edurv32_pc_sva u_sva (.*);
