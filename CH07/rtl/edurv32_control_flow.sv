module edurv32_control_flow (
  input  logic [31:0] pc_i,
  input  logic [31:0] rs1_i,
  input  logic [31:0] rs2_i,
  input  logic [31:0] imm_i,
  input  logic [2:0]  funct3_i,
  input  logic        is_branch_i,
  input  logic        is_jal_i,
  input  logic        is_jalr_i,
  output logic [31:0] next_pc_o,
  output logic [31:0] link_o,
  output logic        branch_taken_o,
  output logic        redirect_o,
  output logic        target_misaligned_o,
  output logic        illegal_o
);
  logic        condition, bad_relation, overlap;
  logic [31:0] sequential_pc, base, sum, target;

  edurv32_branch_compare u_compare (
    .rs1_i(rs1_i), .rs2_i(rs2_i), .funct3_i(funct3_i), .taken_o(condition), .illegal_o(bad_relation)
  );

  // candidates: one adder, the base is rs1 for JALR and the current PC otherwise
  assign sequential_pc = pc_i + 32'd4;
  assign base          = is_jalr_i ? rs1_i : pc_i;
  assign sum           = base + imm_i;
  assign target        = is_jalr_i ? {sum[31:1], 1'b0} : sum;

  // legality first, then the redirect decision
  assign overlap        = (is_branch_i && is_jal_i) || (is_branch_i && is_jalr_i) || (is_jal_i && is_jalr_i);
  assign illegal_o      = overlap || (is_branch_i && bad_relation) || (is_jalr_i && funct3_i != 3'b000);
  assign branch_taken_o = is_branch_i && condition && !illegal_o;
  assign redirect_o     = !illegal_o && (is_jalr_i || is_jal_i || branch_taken_o);

  assign next_pc_o           = redirect_o ? target : sequential_pc;
  assign link_o              = sequential_pc;
  assign target_misaligned_o = redirect_o && (target[1:0] != 2'b00);
endmodule
