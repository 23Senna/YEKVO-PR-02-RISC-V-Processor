// Machine word -> fields -> register reads -> ALU. rd is information only: nothing is written back.
module edurv32_decode_slice (
  input  logic        clk_i,
  input  logic [31:0] instruction_i,
  input  logic        rf_we_i,
  input  logic [4:0]  rf_waddr_i,
  input  logic [31:0] rf_wdata_i,
  output logic [4:0]  rd_o,
  output logic [4:0]  rs1_o,
  output logic [4:0]  rs2_o,
  output logic [3:0]  alu_operation_o,
  output logic        operand_b_is_imm_o,
  output logic        valid_o,
  output logic        illegal_o,
  output logic [31:0] rs1_data_o,
  output logic [31:0] rs2_data_o,
  output logic [31:0] result_o
);
  logic [6:0] opcode, funct7;
  logic [2:0] funct3;
  edurv32_instruction_fields u_fields (
    .instruction_i(instruction_i), .opcode_o(opcode), .rd_o(rd_o), .funct3_o(funct3), .rs1_o(rs1_o), .rs2_o(rs2_o), .funct7_o(funct7)
  );
  edurv32_alu_decode u_decode (
    .opcode_i(opcode), .funct3_i(funct3), .funct7_i(funct7), .alu_operation_o(alu_operation_o),
    .operand_b_is_imm_o(operand_b_is_imm_o), .valid_o(valid_o), .illegal_o(illegal_o)
  );
  /* verilator lint_off PINCONNECTEMPTY */
  edurv32_rf_alu_slice u_exec (
    .clk_i(clk_i), .rs1_addr_i(rs1_o), .rs2_addr_i(rs2_o), .rf_we_i(rf_we_i), .rf_waddr_i(rf_waddr_i), .rf_wdata_i(rf_wdata_i),
    .operation_i(alu_operation_o), .rs1_data_o(rs1_data_o), .rs2_data_o(rs2_data_o), .result_o(result_o),
    .zero_o(), .negative_o(), .carry_o(), .overflow_o(), .illegal_o()
  );
  /* verilator lint_on PINCONNECTEMPTY */
endmodule
