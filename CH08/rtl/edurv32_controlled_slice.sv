// Chapter 6 fields and immediate, Chapter 7 PC and control flow, Chapter 8 datapath.
// The route controls are inputs. Chapter 9 generates them from the instruction.
module edurv32_controlled_slice (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic        commit_i,
  input  logic [31:0] instruction_i,
  input  logic [2:0]  imm_kind_i,
  input  logic [3:0]  alu_operation_i,
  input  logic [1:0]  alu_a_sel_i,
  input  logic        alu_b_sel_i,
  input  logic [1:0]  wb_sel_i,
  input  logic        rf_we_i,
  input  logic        is_branch_i,
  input  logic        is_jal_i,
  input  logic        is_jalr_i,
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
  output logic        redirect_o,
  output logic        target_misaligned_o,
  output logic        illegal_o,
  output logic        rf_commit_o
);
  logic [4:0]  rs1, rs2, rd;
  logic [2:0]  funct3;
  logic        illegal_kind, illegal_path, illegal_flow, accept;
  logic [31:0] accepted_pc;

  assign illegal_o   = illegal_kind || illegal_path || illegal_flow;
  assign accept      = commit_i && !illegal_o && !target_misaligned_o; // ADR-CH08-002
  assign rf_commit_o = rf_we_i && accept;
  assign accepted_pc = accept ? next_pc_o : pc_o;

  /* verilator lint_off PINCONNECTEMPTY */
  edurv32_instruction_fields u_fields (
    .instruction_i(instruction_i), .opcode_o(), .rd_o(rd), .funct3_o(funct3), .rs1_o(rs1), .rs2_o(rs2), .funct7_o()
  );
  edurv32_imm_gen u_imm (.instruction_i(instruction_i), .imm_kind_i(imm_kind_i), .imm_o(imm_o), .illegal_kind_o(illegal_kind));
  edurv32_single_cycle_datapath u_datapath (
    .clk_i(clk_i), .pc_i(pc_o), .rs1_addr_i(rs1), .rs2_addr_i(rs2), .rd_addr_i(rd), .imm_i(imm_o),
    .alu_operation_i(alu_operation_i), .alu_a_sel_i(alu_a_sel_i), .alu_b_sel_i(alu_b_sel_i), .wb_sel_i(wb_sel_i), .rf_we_i(rf_commit_o),
    .rs1_data_o(rs1_data_o), .rs2_data_o(rs2_data_o), .alu_a_o(alu_a_o), .alu_b_o(alu_b_o), .alu_result_o(alu_result_o), .wb_data_o(wb_data_o),
    .alu_zero_o(), .alu_negative_o(), .alu_carry_o(), .alu_overflow_o(), .illegal_o(illegal_path)
  );
  /* verilator lint_on PINCONNECTEMPTY */
  edurv32_control_flow u_flow (
    .pc_i(pc_o), .rs1_i(rs1_data_o), .rs2_i(rs2_data_o), .imm_i(imm_o), .funct3_i(funct3),
    .is_branch_i(is_branch_i), .is_jal_i(is_jal_i), .is_jalr_i(is_jalr_i), .next_pc_o(next_pc_o), .link_o(link_o),
    .branch_taken_o(branch_taken_o), .redirect_o(redirect_o), .target_misaligned_o(target_misaligned_o), .illegal_o(illegal_flow)
  );
  edurv32_pc u_pc (.clk_i(clk_i), .rst_ni(rst_ni), .next_pc_i(accepted_pc), .pc_o(pc_o));
endmodule
