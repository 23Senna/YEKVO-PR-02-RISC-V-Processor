module edurv32_field_router (
  input  logic [4:0]  rs1_i,
  input  logic [4:0]  rs2_i,
  input  logic [4:0]  rd_i,
  input  logic [1:0]  sel_i,
  output logic [4:0]  field_o,
  output logic [31:0] onehot_o,
  output logic        illegal_o
);
  edurv32_mux #(.NUM(3), .WIDTH(5)) u_mux (
    .data_i({rd_i, rs2_i, rs1_i}), .sel_i(sel_i), .y_o(field_o), .sel_illegal_o(illegal_o)
  );
  edurv32_decoder #(.N(5)) u_dec (.index_i(field_o), .enable_i(!illegal_o), .onehot_o(onehot_o));
endmodule
