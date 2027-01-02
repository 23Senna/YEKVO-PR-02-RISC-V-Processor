// Meaning of the instruction in IF/ID: register numbers, source use, immediate and every control field. Connects the decoders of Chapters 6, 9, 10 and 15.
module edurv32_core_decode (
  input  edurv32_pipe_pkg::if_id_t if_id_i,
  input  logic [31:0]              rs1_value_i,    // register file, or the value that is written in this cycle
  input  logic [31:0]              rs2_value_i,
  output logic [4:0]               rs1_o,
  output logic [4:0]               rs2_o,
  output logic                     use_rs1_o,
  output logic                     use_rs2_o,
  output edurv32_pipe_pkg::id_ex_t id_ex_o
);
  logic [6:0]  opcode, funct7;
  logic [3:0]  dec_op;
  logic [2:0]  imm_kind;
  logic        dec_valid, dec_illegal;
  assign id_ex_o.pc        = if_id_i.pc;
  assign id_ex_o.instr     = if_id_i.instr;
  assign id_ex_o.rs1_value = rs1_value_i;
  assign id_ex_o.rs2_value = rs2_value_i;
  edurv32_instruction_fields u_fields (.instruction_i(if_id_i.instr), .opcode_o(opcode), .rd_o(id_ex_o.rd), .funct3_o(id_ex_o.funct3), .rs1_o(rs1_o), .rs2_o(rs2_o), .funct7_o(funct7));
  /* verilator lint_off PINCONNECTEMPTY */
  edurv32_alu_decode u_alu_decode (.opcode_i(opcode), .funct3_i(id_ex_o.funct3), .funct7_i(funct7), .alu_operation_o(dec_op), .operand_b_is_imm_o(), .valid_o(dec_valid), .illegal_o(dec_illegal));
  /* verilator lint_on PINCONNECTEMPTY */
  edurv32_control_unit u_control (
    .opcode_i(opcode), .funct3_i(id_ex_o.funct3), .alu_dec_operation_i(dec_op), .alu_dec_valid_i(dec_valid), .alu_dec_illegal_i(dec_illegal),
    .imm_kind_o(imm_kind), .alu_operation_o(id_ex_o.alu_op), .alu_a_sel_o(id_ex_o.a_sel), .alu_b_sel_o(id_ex_o.b_sel), .wb_sel_o(id_ex_o.wb_sel), .rf_we_o(id_ex_o.rf_write),
    .is_branch_o(id_ex_o.is_branch), .is_jal_o(id_ex_o.is_jal), .is_jalr_o(id_ex_o.is_jalr), .supported_o(id_ex_o.base_supported), .deferred_o(id_ex_o.base_deferred), .illegal_o(id_ex_o.base_illegal)
  );
  edurv32_imm_gen u_imm (.instruction_i(if_id_i.instr), .imm_kind_i(imm_kind), .imm_o(id_ex_o.imm), .illegal_kind_o(id_ex_o.internal_illegal));
  edurv32_mem_decode u_mem_decode (.opcode_i(opcode), .funct3_i(id_ex_o.funct3), .is_load_o(id_ex_o.is_load), .is_store_o(id_ex_o.is_store), .size_o(id_ex_o.mem_size), .load_unsigned_o(id_ex_o.load_unsigned), .supported_o(id_ex_o.mem_supported), .illegal_o(id_ex_o.mem_illegal));
  edurv32_source_use u_source_use (.opcode_i(opcode), .supported_i(id_ex_o.base_supported || id_ex_o.mem_supported), .use_rs1_o(use_rs1_o), .use_rs2_o(use_rs2_o));
endmodule
