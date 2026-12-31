module edurv32_mem_path_sva (input logic is_load_i, is_store_i, supported_i, mem_read_o, mem_write_o, access_misaligned_o, input logic [1:0] size_i, input logic [31:0] effective_addr_i, mem_addr_o);
  always_comb begin
    a_port_aligned: assert final (mem_addr_o[1:0] == 2'b00 && mem_addr_o[31:2] == effective_addr_i[31:2]);
    a_half_aligned: assert final (!((mem_read_o || mem_write_o) && size_i == 2'd1) || !effective_addr_i[0]);
    a_word_aligned: assert final (!((mem_read_o || mem_write_o) && size_i == 2'd2) || effective_addr_i[1:0] == 2'b00);
    a_report:       assert final (!(supported_i && (is_load_i || is_store_i)) || $onehot({mem_read_o, mem_write_o, access_misaligned_o}));
    a_blocked:      assert final (!access_misaligned_o || !(mem_read_o || mem_write_o));
  end
endmodule
bind edurv32_mem_path edurv32_mem_path_sva u_sva (.*);
