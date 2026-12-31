module edurv32_datapath_select (
  input  logic [31:0] rs1_data_i,
  input  logic [31:0] rs2_data_i,
  input  logic [31:0] pc_i,
  input  logic [31:0] imm_i,
  input  logic [31:0] alu_result_i,
  input  logic [1:0]  alu_a_sel_i,
  input  logic        alu_b_sel_i,
  input  logic [1:0]  wb_sel_i,
  output logic [31:0] alu_a_o,
  output logic [31:0] alu_b_o,
  output logic [31:0] wb_data_o,
  output logic        illegal_o
);
  logic        illegal_a, illegal_wb;
  logic [31:0] link;

  assign link      = pc_i + 32'd4;
  assign illegal_o = illegal_a || illegal_wb;

  edurv32_alu_a_select u_a (.rs1_data_i(rs1_data_i), .pc_i(pc_i), .sel_i(alu_a_sel_i), .data_o(alu_a_o), .illegal_o(illegal_a));
  edurv32_alu_b_select u_b (.rs2_data_i(rs2_data_i), .imm_i(imm_i), .sel_i(alu_b_sel_i), .data_o(alu_b_o));
  edurv32_wb_select    u_w (.alu_result_i(alu_result_i), .link_i(link), .imm_i(imm_i), .sel_i(wb_sel_i), .data_o(wb_data_o), .illegal_o(illegal_wb));
endmodule
