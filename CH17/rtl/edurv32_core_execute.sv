// Execute responsibility: fresh operands, arithmetic, effective address, branch decision and target. Everything it produces belongs to the instruction in ID/EX.
module edurv32_core_execute (
  input  edurv32_pipe_pkg::id_ex_t  id_ex_i,
  input  logic [1:0]                fwd_a_i,
  input  logic [1:0]                fwd_b_i,
  input  logic [31:0]               mem_value_i,     // value of the producer in EX/MEM
  input  logic [31:0]               wb_value_i,      // value of the producer in MEM/WB
  output logic [31:0]               rs1_value_o,     // operands after forwarding, for observation
  output logic [31:0]               rs2_value_o,
  output logic                      taken_o,
  output logic                      permitted_o,     // the instruction may change the PC
  output logic [31:0]               target_o,
  output edurv32_pipe_pkg::ex_mem_t ex_mem_o
);
  logic [31:0] alu_a, alu_b, alu_result, wb_value;
  logic        route_illegal, alu_illegal, flow_illegal;
  edurv32_operand_mux u_operand_a (.sel_i(fwd_a_i), .id_ex_i(id_ex_i.rs1_value), .mem_wb_i(wb_value_i), .ex_mem_i(mem_value_i), .value_o(rs1_value_o));
  edurv32_operand_mux u_operand_b (.sel_i(fwd_b_i), .id_ex_i(id_ex_i.rs2_value), .mem_wb_i(wb_value_i), .ex_mem_i(mem_value_i), .value_o(rs2_value_o));
  edurv32_datapath_select u_select (
    .rs1_data_i(rs1_value_o), .rs2_data_i(rs2_value_o), .pc_i(id_ex_i.pc), .imm_i(id_ex_i.imm), .alu_result_i(alu_result),
    .alu_a_sel_i(id_ex_i.a_sel), .alu_b_sel_i(id_ex_i.b_sel || id_ex_i.mem_supported), .wb_sel_i(id_ex_i.wb_sel), .alu_a_o(alu_a), .alu_b_o(alu_b), .wb_data_o(wb_value), .illegal_o(route_illegal)
  );
  /* verilator lint_off PINCONNECTEMPTY */
  edurv32_alu u_alu (.a_i(alu_a), .b_i(alu_b), .operation_i(id_ex_i.alu_op), .result_o(alu_result), .zero_o(), .negative_o(), .carry_o(), .overflow_o(), .illegal_o(alu_illegal));
  edurv32_control_flow u_flow (
    .pc_i(id_ex_i.pc), .rs1_i(rs1_value_o), .rs2_i(rs2_value_o), .imm_i(id_ex_i.imm), .funct3_i(id_ex_i.funct3), .is_branch_i(id_ex_i.is_branch), .is_jal_i(id_ex_i.is_jal), .is_jalr_i(id_ex_i.is_jalr),
    .next_pc_o(target_o), .link_o(), .branch_taken_o(), .redirect_o(taken_o), .target_misaligned_o(ex_mem_o.target_misaligned), .illegal_o(flow_illegal)
  );
  /* verilator lint_on PINCONNECTEMPTY */
  assign permitted_o               = id_ex_i.base_supported && !ex_mem_o.internal_illegal && !ex_mem_o.target_misaligned;
  assign ex_mem_o.pc               = id_ex_i.pc;
  assign ex_mem_o.instr            = id_ex_i.instr;
  assign ex_mem_o.result           = id_ex_i.mem_supported ? alu_result : wb_value;
  assign ex_mem_o.store_data       = rs2_value_o;
  assign ex_mem_o.next_pc          = target_o;
  assign ex_mem_o.rd               = id_ex_i.rd;
  assign ex_mem_o.rf_write         = id_ex_i.rf_write;
  assign ex_mem_o.is_load          = id_ex_i.is_load;
  assign ex_mem_o.is_store         = id_ex_i.is_store;
  assign ex_mem_o.mem_size         = id_ex_i.mem_size;
  assign ex_mem_o.load_unsigned    = id_ex_i.load_unsigned;
  assign ex_mem_o.base_supported   = id_ex_i.base_supported;
  assign ex_mem_o.base_deferred    = id_ex_i.base_deferred;
  assign ex_mem_o.base_illegal     = id_ex_i.base_illegal;
  assign ex_mem_o.mem_supported    = id_ex_i.mem_supported;
  assign ex_mem_o.mem_illegal      = id_ex_i.mem_illegal;
  assign ex_mem_o.internal_illegal = id_ex_i.internal_illegal || route_illegal || alu_illegal || flow_illegal;
endmodule
