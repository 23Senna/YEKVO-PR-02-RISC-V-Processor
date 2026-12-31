module edurv32_mem_decode_sva (input logic is_load_o, is_store_o, load_unsigned_o, supported_o, illegal_o, input logic [1:0] size_o);
  always_comb begin
    a_decode:  assert final ($onehot0({supported_o, illegal_o}) && (supported_o || illegal_o) == (is_load_o || is_store_o));
    a_size:    assert final (size_o != 2'd3);
    a_unsigned_load: assert final (!load_unsigned_o || (is_load_o && size_o != 2'd2));
  end
endmodule
bind edurv32_mem_decode edurv32_mem_decode_sva u_sva (.*);
