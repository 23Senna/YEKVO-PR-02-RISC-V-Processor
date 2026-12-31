module edurv32_pc_sva (input logic clk_i, rst_ni, input logic [31:0] next_pc_i, pc_o);
  a_reset_zero: assert property (@(posedge clk_i) !rst_ni |-> pc_o == 32'b0);
  a_accept:     assert property (@(posedge clk_i) disable iff (!rst_ni) $past(rst_ni) |-> pc_o == $past(next_pc_i));
endmodule
bind edurv32_pc edurv32_pc_sva u_sva (.*);
