module edurv32_store_unit_sva (input logic [1:0] size_i, byte_offset_i, input logic [3:0] mem_wstrb_o);
  always_comb begin
    a_byte: assert final (size_i != 2'd0 || ($onehot(mem_wstrb_o) && mem_wstrb_o[byte_offset_i]));
    a_half: assert final (size_i != 2'd1 || byte_offset_i[0] || mem_wstrb_o == (byte_offset_i[1] ? 4'b1100 : 4'b0011));
    a_word: assert final (size_i != 2'd2 || mem_wstrb_o == 4'b1111);
  end
endmodule
bind edurv32_store_unit edurv32_store_unit_sva u_sva (.*);
