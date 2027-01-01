// Multi-cycle EduRV-32: the unchanged blocks of Chapters 4 to 11, with temporary registers and a five-phase controller.
// Same ports as the single-cycle core, plus phase_o. Status and commit outputs are valid only in COMMIT.
module edurv32_multicycle_core (
  input  logic        clk_i,
  input  logic        rst_ni,
  output logic [31:0] imem_addr_o,
  input  logic [31:0] imem_rdata_i,
  output logic [31:0] mem_addr_o,
  output logic        mem_read_o,
  output logic        mem_write_o,
  output logic [31:0] mem_wdata_o,
  output logic [3:0]  mem_wstrb_o,
  input  logic [31:0] mem_rdata_i,
  output logic        supported_o,
  output logic        deferred_o,
  output logic        illegal_o,
  output logic        access_misaligned_o,
  output logic        target_misaligned_o,
  output logic        commit_valid_o,
  output logic [31:0] commit_pc_o,
  output logic [31:0] commit_insn_o,
  output logic        commit_rd_we_o,
  output logic [4:0]  commit_rd_addr_o,
  output logic [31:0] commit_rd_data_o,
  output logic [2:0]  phase_o
);
  logic [31:0] pc, next_pc, next_pc_raw, imm, rs1_data, rs2_data, alu_a, alu_b, alu_result, exec_value, legacy_wb, load_data, rf_wdata;
  logic [31:0] instr_q, instr_pc_q, a_q, b_q, imm_q, exec_q, mdr_q;
  logic [6:0]  opcode, funct7;
  logic [4:0]  rd, rs1, rs2;
  logic [2:0]  funct3, imm_kind;
  logic [3:0]  dec_op, ctl_alu_op, strobes;
  logic [1:0]  ctl_a_sel, ctl_wb_sel, mem_size;
  logic        dec_valid, dec_illegal, ctl_b_sel, ctl_rf_we, is_branch, is_jal, is_jalr, ch9_supported, ch9_deferred, ch9_illegal;
  logic        mem_is_load, mem_is_store, mem_unsigned, mem_supported, mem_illegal, read_raw, write_raw, access_misaligned_raw, target_misaligned_raw;
  logic        imm_illegal, route_illegal, alu_illegal, flow_illegal, redirect_raw, raw_supported, accept, rf_write, rf_we, pc_we, store_we;
  logic        ir_we, operand_we, exec_we, mem_phase, mdr_we, commit, invalid_state, instr_valid_q, cond_q;
  logic        st_supported, st_deferred, st_illegal, st_access, st_target;

  // time: controller and temporary registers
  edurv32_mc_controller u_controller (
    .clk_i(clk_i), .rst_ni(rst_ni), .is_memory_i(mem_is_load || mem_is_store), .early_unhandled_i(st_deferred || st_illegal), .mem_complete_i(1'b1), .phase_o(phase_o),
    .ir_we_o(ir_we), .operand_we_o(operand_we), .exec_we_o(exec_we), .mem_phase_o(mem_phase), .mdr_we_o(mdr_we), .commit_o(commit), .invalid_state_o(invalid_state)
  );
  edurv32_mc_state u_state (
    .clk_i(clk_i), .rst_ni(rst_ni), .ir_we_i(ir_we), .operand_we_i(operand_we), .exec_we_i(exec_we), .mdr_we_i(mdr_we && mem_read_o), .release_i(commit || invalid_state),
    .instr_i(imem_rdata_i), .pc_i(pc), .rs1_value_i(rs1_data), .rs2_value_i(rs2_data), .imm_i(imm), .exec_value_i(exec_value), .cond_i(redirect_raw), .mem_rdata_i(mem_rdata_i),
    .instr_valid_q(instr_valid_q), .instr_q(instr_q), .instr_pc_q(instr_pc_q), .a_q(a_q), .b_q(b_q), .imm_q(imm_q), .exec_q(exec_q), .cond_q(cond_q), .mdr_q(mdr_q)
  );

  // FETCH
  assign imem_addr_o = pc;
  edurv32_pc u_pc (.clk_i(clk_i), .rst_ni(rst_ni), .next_pc_i(pc_we ? next_pc : pc), .pc_o(pc));

  /* verilator lint_off PINCONNECTEMPTY */
  // DECODE, always from the captured instruction
  edurv32_instruction_fields u_fields (.instruction_i(instr_q), .opcode_o(opcode), .rd_o(rd), .funct3_o(funct3), .rs1_o(rs1), .rs2_o(rs2), .funct7_o(funct7));
  edurv32_alu_decode u_alu_decode (.opcode_i(opcode), .funct3_i(funct3), .funct7_i(funct7), .alu_operation_o(dec_op), .operand_b_is_imm_o(), .valid_o(dec_valid), .illegal_o(dec_illegal));
  edurv32_control_unit u_control (
    .opcode_i(opcode), .funct3_i(funct3), .alu_dec_operation_i(dec_op), .alu_dec_valid_i(dec_valid), .alu_dec_illegal_i(dec_illegal),
    .imm_kind_o(imm_kind), .alu_operation_o(ctl_alu_op), .alu_a_sel_o(ctl_a_sel), .alu_b_sel_o(ctl_b_sel), .wb_sel_o(ctl_wb_sel), .rf_we_o(ctl_rf_we),
    .is_branch_o(is_branch), .is_jal_o(is_jal), .is_jalr_o(is_jalr), .supported_o(ch9_supported), .deferred_o(ch9_deferred), .illegal_o(ch9_illegal)
  );
  edurv32_imm_gen u_imm (.instruction_i(instr_q), .imm_kind_i(imm_kind), .imm_o(imm), .illegal_kind_o(imm_illegal));
  edurv32_mem_decode u_mem_decode (.opcode_i(opcode), .funct3_i(funct3), .is_load_o(mem_is_load), .is_store_o(mem_is_store), .size_o(mem_size), .load_unsigned_o(mem_unsigned), .supported_o(mem_supported), .illegal_o(mem_illegal));
  edurv32_regfile u_regfile (.clk_i(clk_i), .raddr1_i(rs1), .raddr2_i(rs2), .rdata1_o(rs1_data), .rdata2_o(rs2_data), .we_i(rf_we), .waddr_i(rd), .wdata_i(rf_wdata));

  // EXECUTE, from the captured operands. exec_q holds the ALU result, the memory address or the next address of a branch or jump.
  edurv32_datapath_select u_select (
    .rs1_data_i(a_q), .rs2_data_i(b_q), .pc_i(instr_pc_q), .imm_i(imm_q), .alu_result_i(exec_q),
    .alu_a_sel_i(ctl_a_sel), .alu_b_sel_i(ctl_b_sel || mem_supported), .wb_sel_i(ctl_wb_sel), .alu_a_o(alu_a), .alu_b_o(alu_b), .wb_data_o(legacy_wb), .illegal_o(route_illegal)
  );
  edurv32_alu u_alu (.a_i(alu_a), .b_i(alu_b), .operation_i(ctl_alu_op), .result_o(alu_result), .zero_o(), .negative_o(), .carry_o(), .overflow_o(), .illegal_o(alu_illegal));
  edurv32_control_flow u_flow (
    .pc_i(instr_pc_q), .rs1_i(a_q), .rs2_i(b_q), .imm_i(imm_q), .funct3_i(funct3), .is_branch_i(is_branch), .is_jal_i(is_jal), .is_jalr_i(is_jalr),
    .next_pc_o(next_pc_raw), .link_o(), .branch_taken_o(), .redirect_o(redirect_raw), .target_misaligned_o(), .illegal_o(flow_illegal)
  );
  /* verilator lint_on PINCONNECTEMPTY */
  assign exec_value = (is_branch || is_jal || is_jalr) ? next_pc_raw : alu_result;

  // MEMORY: the read request. The store is prepared here and released in COMMIT.
  edurv32_mem_path u_mem_path (
    .is_load_i(mem_is_load), .is_store_i(mem_is_store), .supported_i(mem_supported), .size_i(mem_size), .effective_addr_i(exec_q),
    .mem_addr_o(mem_addr_o), .mem_read_o(read_raw), .mem_write_o(write_raw), .access_misaligned_o(access_misaligned_raw)
  );
  edurv32_store_unit u_store (.rs2_data_i(b_q), .byte_offset_i(exec_q[1:0]), .size_i(mem_size), .mem_wdata_o(mem_wdata_o), .mem_wstrb_o(strobes));
  assign mem_read_o = mem_phase && accept && read_raw;

  // COMMIT: final status, value for rd, next PC
  edurv32_load_unit u_load (.mem_rdata_i(mdr_q), .byte_offset_i(exec_q[1:0]), .size_i(mem_size), .unsigned_i(mem_unsigned), .load_data_o(load_data));
  assign target_misaligned_raw = cond_q && (exec_q[1:0] != 2'b00);
  edurv32_status_compose u_status (
    .ch9_supported_i(ch9_supported), .ch9_deferred_i(ch9_deferred), .ch9_illegal_i(ch9_illegal), .is_memory_i(mem_is_load || mem_is_store), .mem_supported_i(mem_supported), .mem_illegal_i(mem_illegal),
    .access_misaligned_i(access_misaligned_raw), .target_misaligned_i(target_misaligned_raw), .internal_illegal_i(imm_illegal || route_illegal || alu_illegal || flow_illegal || !instr_valid_q),
    .raw_supported_o(raw_supported), .supported_o(st_supported), .deferred_o(st_deferred), .illegal_o(st_illegal), .access_misaligned_o(st_access), .target_misaligned_o(st_target)
  );
  edurv32_commit_compose u_commit (
    .raw_supported_i(raw_supported), .deferred_i(st_deferred), .illegal_i(st_illegal), .access_misaligned_i(st_access), .target_misaligned_i(st_target),
    .legacy_rf_we_i(ctl_rf_we), .legacy_wb_i(legacy_wb), .load_i(mem_is_load), .load_data_i(load_data), .accept_o(accept), .rf_we_o(rf_write), .rf_wdata_o(rf_wdata)
  );
  edurv32_mc_commit_gate u_gate (.commit_i(commit), .accept_i(accept), .rf_write_i(rf_write), .store_i(write_raw), .rf_we_o(rf_we), .mem_write_o(store_we), .pc_we_o(pc_we));
  assign next_pc     = cond_q ? exec_q : instr_pc_q + 32'd4;
  assign mem_write_o = store_we;
  assign mem_wstrb_o = mem_write_o ? strobes : 4'b0000;

  // trace
  assign {supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o} = commit ? {st_supported, st_deferred, st_illegal, st_access, st_target} : 5'b00000;
  assign commit_valid_o   = pc_we;
  assign commit_pc_o      = instr_pc_q;
  assign commit_insn_o    = instr_q;
  assign commit_rd_we_o   = rf_we && (rd != 5'd0);
  assign commit_rd_addr_o = rd;
  assign commit_rd_data_o = rf_wdata;
endmodule
