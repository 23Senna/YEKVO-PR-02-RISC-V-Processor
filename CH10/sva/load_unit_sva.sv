module edurv32_load_unit_sva (input logic [1:0] size_i, input logic unsigned_i, input logic [31:0] load_data_o);
  always_comb begin
    a_signed:   assert final (unsigned_i || ((size_i != 2'd0 || load_data_o[31:8] == {24{load_data_o[7]}}) && (size_i != 2'd1 || load_data_o[31:16] == {16{load_data_o[15]}})));
    a_unsigned: assert final (!unsigned_i || ((size_i != 2'd0 || load_data_o[31:8] == 0) && (size_i != 2'd1 || load_data_o[31:16] == 0)));
  end
endmodule
bind edurv32_load_unit edurv32_load_unit_sva u_sva (.*);
