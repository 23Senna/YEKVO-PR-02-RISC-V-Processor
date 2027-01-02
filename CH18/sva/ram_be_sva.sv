// Only the selected byte lanes of the RAM change.
module edurv32_ram_be_sva #(parameter int WORD_BITS = 8) (input logic clk_i, sel_i, we_i, input logic [WORD_BITS-1:0] index_i, input logic [3:0] be_i, input logic [31:0] wdata_i, rdata_o);
  logic [WORD_BITS-1:0] idx_q; logic [31:0] old_q, new_q; logic ok = 0; always_ff @(posedge clk_i) begin idx_q <= index_i; old_q <= rdata_o; ok <= 1'b1; for (int i = 0; i < 4; i++) new_q[8*i +: 8] <= sel_i && we_i && be_i[i] ? wdata_i[8*i +: 8] : rdata_o[8*i +: 8]; end
  a_lanes:         assert property (@(posedge clk_i) ok && index_i == idx_q |-> rdata_o == new_q);
endmodule
bind edurv32_ram_be edurv32_ram_be_sva #(.WORD_BITS(WORD_BITS)) u_ram_be_sva (.*);
