module edurv32_alu_b_select (
  input  logic [31:0] rs2_data_i,
  input  logic [31:0] imm_i,
  input  logic        sel_i,
  output logic [31:0] data_o
);
  assign data_o = sel_i ? imm_i : rs2_data_i;
endmodule
