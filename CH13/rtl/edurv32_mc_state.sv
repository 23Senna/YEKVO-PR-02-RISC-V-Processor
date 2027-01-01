// Temporary registers between the phases. They are not visible to software. Each group has its own write enable.
module edurv32_mc_state (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic        ir_we_i,
  input  logic        operand_we_i,
  input  logic        exec_we_i,
  input  logic        mdr_we_i,
  input  logic        release_i,
  input  logic [31:0] instr_i,
  input  logic [31:0] pc_i,
  input  logic [31:0] rs1_value_i,
  input  logic [31:0] rs2_value_i,
  input  logic [31:0] imm_i,
  input  logic [31:0] exec_value_i,
  input  logic        cond_i,
  input  logic [31:0] mem_rdata_i,
  output logic        instr_valid_q,
  output logic [31:0] instr_q,
  output logic [31:0] instr_pc_q,
  output logic [31:0] a_q,
  output logic [31:0] b_q,
  output logic [31:0] imm_q,
  output logic [31:0] exec_q,
  output logic        cond_q,
  output logic [31:0] mdr_q
);
  always_ff @(posedge clk_i or negedge rst_ni) begin
    if (!rst_ni) begin
      instr_valid_q <= 1'b0;
      instr_q       <= 32'b0;
      instr_pc_q    <= 32'b0;
      a_q           <= 32'b0;
      b_q           <= 32'b0;
      imm_q         <= 32'b0;
      exec_q        <= 32'b0;
      cond_q        <= 1'b0;
      mdr_q         <= 32'b0;
    end else begin
      if (release_i) instr_valid_q <= 1'b0;   // end of the instruction, or an invalid controller state
      if (ir_we_i) begin
        instr_valid_q <= 1'b1;
        instr_q       <= instr_i;
        instr_pc_q    <= pc_i;
      end
      if (operand_we_i) begin
        a_q   <= rs1_value_i;
        b_q   <= rs2_value_i;
        imm_q <= imm_i;
      end
      if (exec_we_i) begin
        exec_q <= exec_value_i;
        cond_q <= cond_i;
      end
      if (mdr_we_i) mdr_q <= mem_rdata_i;
    end
  end
endmodule
