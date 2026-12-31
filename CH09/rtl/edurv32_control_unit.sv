module edurv32_control_unit (
  input  logic [6:0] opcode_i,
  input  logic [2:0] funct3_i,
  input  logic [3:0] alu_dec_operation_i,
  input  logic       alu_dec_valid_i,
  input  logic       alu_dec_illegal_i,
  output logic [2:0] imm_kind_o,
  output logic [3:0] alu_operation_o,
  output logic [1:0] alu_a_sel_o,
  output logic       alu_b_sel_o,
  output logic [1:0] wb_sel_o,
  output logic       rf_we_o,
  output logic       is_branch_o,
  output logic       is_jal_o,
  output logic       is_jalr_o,
  output logic       supported_o,
  output logic       deferred_o,
  output logic       illegal_o
);
  localparam logic [2:0] IMM_I = 3'd0, IMM_S = 3'd1, IMM_B = 3'd2, IMM_U = 3'd3, IMM_J = 3'd4;
  localparam logic [1:0] A_RS1 = 2'd0, A_PC = 2'd1, WB_ALU = 2'd0, WB_LINK = 2'd1, WB_IMM = 2'd2;
  localparam logic [3:0] ALU_ADD = 4'd0;
  logic arithmetic_ok, relation_ok, writes_rd;

  assign arithmetic_ok = alu_dec_valid_i && !alu_dec_illegal_i;
  assign relation_ok   = (funct3_i[2:1] != 2'b01);

  // 1. instruction class: routes, and whether this class writes rd
  always_comb begin
    imm_kind_o  = IMM_I;
    alu_a_sel_o = A_RS1;
    alu_b_sel_o = 1'b0;
    wb_sel_o    = WB_ALU;
    writes_rd   = 1'b0;
    supported_o = 1'b0;
    deferred_o  = 1'b0;
    case (opcode_i)
      7'b0110011: begin supported_o = arithmetic_ok; writes_rd = 1'b1; end                                             // OP
      7'b0010011: begin supported_o = arithmetic_ok; writes_rd = 1'b1; alu_b_sel_o = 1'b1; end                         // OP-IMM
      7'b0110111: begin supported_o = 1'b1; writes_rd = 1'b1; imm_kind_o = IMM_U; wb_sel_o = WB_IMM; end               // LUI
      7'b0010111: begin supported_o = 1'b1; writes_rd = 1'b1; imm_kind_o = IMM_U; alu_a_sel_o = A_PC; alu_b_sel_o = 1'b1; end // AUIPC
      7'b1101111: begin supported_o = 1'b1; writes_rd = 1'b1; imm_kind_o = IMM_J; wb_sel_o = WB_LINK; end              // JAL
      7'b1100111: begin supported_o = (funct3_i == 3'b000); writes_rd = 1'b1; wb_sel_o = supported_o ? WB_LINK : WB_ALU; end // JALR
      7'b1100011: begin supported_o = relation_ok; imm_kind_o = IMM_B; end                                             // BRANCH
      7'b0000011: deferred_o = 1'b1;                                                                                   // LOAD
      7'b0100011: begin deferred_o = 1'b1; imm_kind_o = IMM_S; end                                                     // STORE
      7'b0001111, 7'b1110011: deferred_o = 1'b1;                                                                       // MISC-MEM, SYSTEM
      default: ;
    endcase
  end

  // 2. everything that can change state needs a supported instruction
  assign illegal_o       = !supported_o && !deferred_o;
  assign rf_we_o         = supported_o && writes_rd;
  assign is_branch_o     = supported_o && (opcode_i == 7'b1100011);
  assign is_jal_o        = supported_o && (opcode_i == 7'b1101111);
  assign is_jalr_o       = supported_o && (opcode_i == 7'b1100111);
  assign alu_operation_o = (supported_o && alu_dec_valid_i && (opcode_i == 7'b0110011 || opcode_i == 7'b0010011)) ? alu_dec_operation_i : ALU_ADD;
endmodule
