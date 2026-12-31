// Machine word -> fields -> register reads -> next address -> PC. rd and link are information only.
module edurv32_cf_slice (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic        commit_i,
  input  logic [31:0] instruction_i,
  input  logic        rf_we_i,
  input  logic [4:0]  rf_waddr_i,
  input  logic [31:0] rf_wdata_i,
  output logic [31:0] pc_o,
  output logic [4:0]  rd_o,
  output logic [31:0] rs1_data_o,
  output logic [31:0] rs2_data_o,
  output logic [31:0] imm_o,
  output logic        is_branch_o,
  output logic        is_jal_o,
  output logic        is_jalr_o,
  output logic [31:0] next_pc_o,
  output logic [31:0] link_o,
  output logic        branch_taken_o,
  output logic        redirect_o,
  output logic        target_misaligned_o,
  output logic        illegal_o
);
  localparam logic [2:0] IMM_I = 3'd0, IMM_B = 3'd2, IMM_J = 3'd4;
  logic [6:0]  opcode;
  logic [2:0]  funct3, imm_kind;
  logic [4:0]  rs1, rs2;
  logic [31:0] accepted_pc;

  /* verilator lint_off PINCONNECTEMPTY */
  edurv32_instruction_fields u_fields (
    .instruction_i(instruction_i), .opcode_o(opcode), .rd_o(rd_o), .funct3_o(funct3), .rs1_o(rs1), .rs2_o(rs2), .funct7_o()
  );
  edurv32_control_decode u_class (.opcode_i(opcode), .is_branch_o(is_branch_o), .is_jal_o(is_jal_o), .is_jalr_o(is_jalr_o));
  assign imm_kind = is_branch_o ? IMM_B : is_jal_o ? IMM_J : IMM_I;
  edurv32_imm_gen u_imm (.instruction_i(instruction_i), .imm_kind_i(imm_kind), .imm_o(imm_o), .illegal_kind_o());
  /* verilator lint_on PINCONNECTEMPTY */
  edurv32_regfile u_regfile (
    .clk_i(clk_i), .raddr1_i(rs1), .raddr2_i(rs2), .rdata1_o(rs1_data_o), .rdata2_o(rs2_data_o),
    .we_i(rf_we_i), .waddr_i(rf_waddr_i), .wdata_i(rf_wdata_i)
  );
  edurv32_control_flow u_flow (
    .pc_i(pc_o), .rs1_i(rs1_data_o), .rs2_i(rs2_data_o), .imm_i(imm_o), .funct3_i(funct3),
    .is_branch_i(is_branch_o), .is_jal_i(is_jal_o), .is_jalr_i(is_jalr_o), .next_pc_o(next_pc_o), .link_o(link_o),
    .branch_taken_o(branch_taken_o), .redirect_o(redirect_o), .target_misaligned_o(target_misaligned_o), .illegal_o(illegal_o)
  );
  // only a legal, aligned transition is committed (ADR-CH07-001)
  assign accepted_pc = (commit_i && !illegal_o && !target_misaligned_o) ? next_pc_o : pc_o;
  edurv32_pc u_pc (.clk_i(clk_i), .rst_ni(rst_ni), .next_pc_i(accepted_pc), .pc_o(pc_o));
endmodule
