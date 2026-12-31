// Chapter 5 register file, Chapter 4 ALU and the Chapter 8 selectors. All controls are explicit inputs.
module edurv32_single_cycle_datapath (
  input  logic        clk_i,
  input  logic [31:0] pc_i,
  input  logic [4:0]  rs1_addr_i,
  input  logic [4:0]  rs2_addr_i,
  input  logic [4:0]  rd_addr_i,
  input  logic [31:0] imm_i,
  input  logic [3:0]  alu_operation_i,
  input  logic [1:0]  alu_a_sel_i,
  input  logic        alu_b_sel_i,
  input  logic [1:0]  wb_sel_i,
  input  logic        rf_we_i,
  output logic [31:0] rs1_data_o,
  output logic [31:0] rs2_data_o,
  output logic [31:0] alu_a_o,
  output logic [31:0] alu_b_o,
  output logic [31:0] alu_result_o,
  output logic [31:0] wb_data_o,
  output logic        alu_zero_o,
  output logic        alu_negative_o,
  output logic        alu_carry_o,
  output logic        alu_overflow_o,
  output logic        illegal_o
);
  logic route_illegal, alu_illegal, rf_write;

  assign illegal_o = route_illegal || alu_illegal;
  assign rf_write  = rf_we_i && !illegal_o; // ADR-CH08-001

  edurv32_regfile u_regfile (
    .clk_i(clk_i), .raddr1_i(rs1_addr_i), .raddr2_i(rs2_addr_i), .rdata1_o(rs1_data_o), .rdata2_o(rs2_data_o),
    .we_i(rf_write), .waddr_i(rd_addr_i), .wdata_i(wb_data_o)
  );
  edurv32_datapath_select u_select (
    .rs1_data_i(rs1_data_o), .rs2_data_i(rs2_data_o), .pc_i(pc_i), .imm_i(imm_i), .alu_result_i(alu_result_o),
    .alu_a_sel_i(alu_a_sel_i), .alu_b_sel_i(alu_b_sel_i), .wb_sel_i(wb_sel_i),
    .alu_a_o(alu_a_o), .alu_b_o(alu_b_o), .wb_data_o(wb_data_o), .illegal_o(route_illegal)
  );
  edurv32_alu u_alu (
    .a_i(alu_a_o), .b_i(alu_b_o), .operation_i(alu_operation_i), .result_o(alu_result_o), .zero_o(alu_zero_o),
    .negative_o(alu_negative_o), .carry_o(alu_carry_o), .overflow_o(alu_overflow_o), .illegal_o(alu_illegal)
  );
endmodule
