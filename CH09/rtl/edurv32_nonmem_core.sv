// The instruction now selects the route: Chapter 6 decode -> Chapter 9 control -> Chapter 8 slice.
module edurv32_nonmem_core (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic        run_i,
  input  logic [31:0] instruction_i,
  output logic [2:0]  imm_kind_o,
  output logic [3:0]  alu_operation_o,
  output logic [1:0]  alu_a_sel_o,
  output logic        alu_b_sel_o,
  output logic [1:0]  wb_sel_o,
  output logic        rf_we_o,
  output logic        is_branch_o,
  output logic        is_jal_o,
  output logic        is_jalr_o,
  output logic        supported_o,
  output logic        deferred_o,
  output logic        illegal_o,
  output logic [31:0] pc_o,
  output logic [31:0] imm_o,
  output logic [31:0] rs1_data_o,
  output logic [31:0] rs2_data_o,
  output logic [31:0] alu_a_o,
  output logic [31:0] alu_b_o,
  output logic [31:0] alu_result_o,
  output logic [31:0] wb_data_o,
  output logic [31:0] next_pc_o,
  output logic [31:0] link_o,
  output logic        branch_taken_o,
  output logic        target_misaligned_o,
  output logic        rf_commit_o
);
  logic [6:0] opcode, funct7;
  logic [2:0] funct3;
  logic [3:0] dec_operation;
  logic       dec_valid, dec_illegal, slice_illegal;

  /* verilator lint_off PINCONNECTEMPTY */
  edurv32_instruction_fields u_fields (.instruction_i(instruction_i), .opcode_o(opcode), .rd_o(), .funct3_o(funct3), .rs1_o(), .rs2_o(), .funct7_o(funct7));
  edurv32_alu_decode u_decode (.opcode_i(opcode), .funct3_i(funct3), .funct7_i(funct7), .alu_operation_o(dec_operation), .operand_b_is_imm_o(), .valid_o(dec_valid), .illegal_o(dec_illegal));
  edurv32_control_unit u_control (
    .opcode_i(opcode), .funct3_i(funct3), .alu_dec_operation_i(dec_operation), .alu_dec_valid_i(dec_valid), .alu_dec_illegal_i(dec_illegal),
    .imm_kind_o(imm_kind_o), .alu_operation_o(alu_operation_o), .alu_a_sel_o(alu_a_sel_o), .alu_b_sel_o(alu_b_sel_o), .wb_sel_o(wb_sel_o), .rf_we_o(rf_we_o),
    .is_branch_o(is_branch_o), .is_jal_o(is_jal_o), .is_jalr_o(is_jalr_o), .supported_o(supported_o), .deferred_o(deferred_o), .illegal_o(illegal_o)
  );
  // only a supported instruction commits (ADR-CH09-001)
  edurv32_controlled_slice u_slice (
    .clk_i(clk_i), .rst_ni(rst_ni), .commit_i(run_i && supported_o), .instruction_i(instruction_i),
    .imm_kind_i(imm_kind_o), .alu_operation_i(alu_operation_o), .alu_a_sel_i(alu_a_sel_o), .alu_b_sel_i(alu_b_sel_o), .wb_sel_i(wb_sel_o), .rf_we_i(rf_we_o),
    .is_branch_i(is_branch_o), .is_jal_i(is_jal_o), .is_jalr_i(is_jalr_o), .pc_o(pc_o), .imm_o(imm_o), .rs1_data_o(rs1_data_o), .rs2_data_o(rs2_data_o),
    .alu_a_o(alu_a_o), .alu_b_o(alu_b_o), .alu_result_o(alu_result_o), .wb_data_o(wb_data_o), .next_pc_o(next_pc_o), .link_o(link_o),
    .branch_taken_o(branch_taken_o), .redirect_o(), .target_misaligned_o(target_misaligned_o), .illegal_o(slice_illegal), .rf_commit_o(rf_commit_o)
  );
  /* verilator lint_on PINCONNECTEMPTY */
  logic unused;
  assign unused = slice_illegal; // the slice repeats the check; it must stay 0 for a supported instruction (assertion a_no_second_illegal)
endmodule
