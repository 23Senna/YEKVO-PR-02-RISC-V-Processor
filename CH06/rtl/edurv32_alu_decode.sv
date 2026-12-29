module edurv32_alu_decode (
  input  logic [6:0] opcode_i,
  input  logic [2:0] funct3_i,
  input  logic [6:0] funct7_i,
  output logic [3:0] alu_operation_o,
  output logic       operand_b_is_imm_o,
  output logic       valid_o,
  output logic       illegal_o
);
  localparam logic [6:0] OPCODE_OP = 7'b0110011, OPCODE_OP_IMM = 7'b0010011;
  localparam logic [6:0] F7_ZERO = 7'b0000000, F7_ALT = 7'b0100000;
  localparam logic [3:0] ALU_ADD = 4'h0, ALU_SUB = 4'h1, ALU_AND = 4'h2, ALU_OR  = 4'h3, ALU_XOR  = 4'h4,
                         ALU_SLL = 4'h5, ALU_SRL = 4'h6, ALU_SRA = 4'h7, ALU_SLT = 4'h8, ALU_SLTU = 4'h9;

  always_comb begin
    alu_operation_o    = ALU_ADD;
    operand_b_is_imm_o = 1'b0;
    valid_o            = 1'b0;
    illegal_o          = 1'b0;
    if (opcode_i == OPCODE_OP) begin
      valid_o = 1'b1;
      unique case ({funct7_i, funct3_i})
        {F7_ZERO, 3'b000}: alu_operation_o = ALU_ADD;
        {F7_ALT,  3'b000}: alu_operation_o = ALU_SUB;
        {F7_ZERO, 3'b111}: alu_operation_o = ALU_AND;
        {F7_ZERO, 3'b110}: alu_operation_o = ALU_OR;
        {F7_ZERO, 3'b100}: alu_operation_o = ALU_XOR;
        {F7_ZERO, 3'b001}: alu_operation_o = ALU_SLL;
        {F7_ZERO, 3'b101}: alu_operation_o = ALU_SRL;
        {F7_ALT,  3'b101}: alu_operation_o = ALU_SRA;
        {F7_ZERO, 3'b010}: alu_operation_o = ALU_SLT;
        {F7_ZERO, 3'b011}: alu_operation_o = ALU_SLTU;
        default: begin valid_o = 1'b0; illegal_o = 1'b1; end
      endcase
    end else if (opcode_i == OPCODE_OP_IMM) begin
      operand_b_is_imm_o = 1'b1;
      valid_o            = 1'b1;
      unique case (funct3_i)
        3'b000: alu_operation_o = ALU_ADD;
        3'b010: alu_operation_o = ALU_SLT;
        3'b011: alu_operation_o = ALU_SLTU;
        3'b100: alu_operation_o = ALU_XOR;
        3'b110: alu_operation_o = ALU_OR;
        3'b111: alu_operation_o = ALU_AND;
        3'b001: begin
          if (funct7_i == F7_ZERO) alu_operation_o = ALU_SLL;
          else begin valid_o = 1'b0; illegal_o = 1'b1; end
        end
        3'b101: begin
          if      (funct7_i == F7_ZERO) alu_operation_o = ALU_SRL;
          else if (funct7_i == F7_ALT)  alu_operation_o = ALU_SRA;
          else begin valid_o = 1'b0; illegal_o = 1'b1; end
        end
        default: begin valid_o = 1'b0; illegal_o = 1'b1; end
      endcase
    end
  end
endmodule
