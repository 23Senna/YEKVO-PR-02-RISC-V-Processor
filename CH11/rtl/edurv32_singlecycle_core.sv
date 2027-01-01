// Complete single-cycle EduRV-32: the unchanged blocks of Chapters 4 to 10 plus the Chapter 11 status and commit composers.
module edurv32_singlecycle_core (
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
  output logic [31:0] commit_rd_data_o
);
  logic [31:0] pc, next_pc_raw, next_pc_commit, imm, rs1_data, rs2_data, alu_a, alu_b, alu_result, legacy_wb, load_data, rf_wdata;
  logic [6:0]  opcode, funct7;
  logic [4:0]  rd, rs1, rs2;
  logic [2:0]  funct3, imm_kind;
  logic [3:0]  dec_op, ctl_alu_op, strobes;
  logic [1:0]  ctl_a_sel, ctl_wb_sel, mem_size;
  logic        dec_valid, dec_illegal, ctl_b_sel, exec_b_sel, ctl_rf_we, is_branch, is_jal, is_jalr, ch9_supported, ch9_deferred, ch9_illegal;
  logic        mem_is_load, mem_is_store, mem_unsigned, mem_supported, mem_illegal, read_raw, write_raw, access_misaligned_raw, target_misaligned_raw;
  logic        imm_illegal, route_illegal, alu_illegal, flow_illegal, raw_supported, accept, rf_we;

  // fetch
  assign imem_addr_o = pc;
  edurv32_pc u_pc (.clk_i(clk_i), .rst_ni(rst_ni), .next_pc_i(next_pc_commit), .pc_o(pc));

  /* verilator lint_off PINCONNECTEMPTY */
  // decode and control
  edurv32_instruction_fields u_fields (.instruction_i(imem_rdata_i), .opcode_o(opcode), .rd_o(rd), .funct3_o(funct3), .rs1_o(rs1), .rs2_o(rs2), .funct7_o(funct7));
  edurv32_alu_decode u_alu_decode (.opcode_i(opcode), .funct3_i(funct3), .funct7_i(funct7), .alu_operation_o(dec_op), .operand_b_is_imm_o(), .valid_o(dec_valid), .illegal_o(dec_illegal));
  edurv32_control_unit u_control (
    .opcode_i(opcode), .funct3_i(funct3), .alu_dec_operation_i(dec_op), .alu_dec_valid_i(dec_valid), .alu_dec_illegal_i(dec_illegal),
    .imm_kind_o(imm_kind), .alu_operation_o(ctl_alu_op), .alu_a_sel_o(ctl_a_sel), .alu_b_sel_o(ctl_b_sel), .wb_sel_o(ctl_wb_sel), .rf_we_o(ctl_rf_we),
    .is_branch_o(is_branch), .is_jal_o(is_jal), .is_jalr_o(is_jalr), .supported_o(ch9_supported), .deferred_o(ch9_deferred), .illegal_o(ch9_illegal)
  );
  edurv32_imm_gen u_imm (.instruction_i(imem_rdata_i), .imm_kind_i(imm_kind), .imm_o(imm), .illegal_kind_o(imm_illegal));
  edurv32_mem_decode u_mem_decode (.opcode_i(opcode), .funct3_i(funct3), .is_load_o(mem_is_load), .is_store_o(mem_is_store), .size_o(mem_size), .load_unsigned_o(mem_unsigned), .supported_o(mem_supported), .illegal_o(mem_illegal));

  // registers and execution. For a load or store Chapter 9 already selects ADD and rs1; only operand B changes to the immediate.
  assign exec_b_sel = ctl_b_sel || mem_supported;
  edurv32_regfile u_regfile (.clk_i(clk_i), .raddr1_i(rs1), .raddr2_i(rs2), .rdata1_o(rs1_data), .rdata2_o(rs2_data), .we_i(rf_we), .waddr_i(rd), .wdata_i(rf_wdata));
  edurv32_datapath_select u_select (
    .rs1_data_i(rs1_data), .rs2_data_i(rs2_data), .pc_i(pc), .imm_i(imm), .alu_result_i(alu_result),
    .alu_a_sel_i(ctl_a_sel), .alu_b_sel_i(exec_b_sel), .wb_sel_i(ctl_wb_sel), .alu_a_o(alu_a), .alu_b_o(alu_b), .wb_data_o(legacy_wb), .illegal_o(route_illegal)
  );
  edurv32_alu u_alu (.a_i(alu_a), .b_i(alu_b), .operation_i(ctl_alu_op), .result_o(alu_result), .zero_o(), .negative_o(), .carry_o(), .overflow_o(), .illegal_o(alu_illegal));
  edurv32_control_flow u_flow (
    .pc_i(pc), .rs1_i(rs1_data), .rs2_i(rs2_data), .imm_i(imm), .funct3_i(funct3), .is_branch_i(is_branch), .is_jal_i(is_jal), .is_jalr_i(is_jalr),
    .next_pc_o(next_pc_raw), .link_o(), .branch_taken_o(), .redirect_o(), .target_misaligned_o(target_misaligned_raw), .illegal_o(flow_illegal)
  );
  /* verilator lint_on PINCONNECTEMPTY */

  // data memory
  edurv32_mem_path u_mem_path (
    .is_load_i(mem_is_load), .is_store_i(mem_is_store), .supported_i(mem_supported), .size_i(mem_size), .effective_addr_i(alu_result),
    .mem_addr_o(mem_addr_o), .mem_read_o(read_raw), .mem_write_o(write_raw), .access_misaligned_o(access_misaligned_raw)
  );
  edurv32_store_unit u_store (.rs2_data_i(rs2_data), .byte_offset_i(alu_result[1:0]), .size_i(mem_size), .mem_wdata_o(mem_wdata_o), .mem_wstrb_o(strobes));
  edurv32_load_unit u_load (.mem_rdata_i(mem_rdata_i), .byte_offset_i(alu_result[1:0]), .size_i(mem_size), .unsigned_i(mem_unsigned), .load_data_o(load_data));

  // final status and commit. Nothing commits while reset is active (ADR-CH11-002).
  edurv32_status_compose u_status (
    .ch9_supported_i(ch9_supported), .ch9_deferred_i(ch9_deferred), .ch9_illegal_i(ch9_illegal), .is_memory_i(mem_is_load || mem_is_store), .mem_supported_i(mem_supported), .mem_illegal_i(mem_illegal),
    .access_misaligned_i(access_misaligned_raw), .target_misaligned_i(target_misaligned_raw), .internal_illegal_i(imm_illegal || route_illegal || alu_illegal || flow_illegal),
    .raw_supported_o(raw_supported), .supported_o(supported_o), .deferred_o(deferred_o), .illegal_o(illegal_o), .access_misaligned_o(access_misaligned_o), .target_misaligned_o(target_misaligned_o)
  );
  edurv32_commit_compose u_commit (
    .raw_supported_i(raw_supported && rst_ni), .deferred_i(deferred_o), .illegal_i(illegal_o), .access_misaligned_i(access_misaligned_o), .target_misaligned_i(target_misaligned_o),
    .legacy_rf_we_i(ctl_rf_we), .legacy_wb_i(legacy_wb), .load_i(mem_is_load), .load_data_i(load_data), .accept_o(accept), .rf_we_o(rf_we), .rf_wdata_o(rf_wdata)
  );
  assign next_pc_commit = accept ? next_pc_raw : pc;
  assign mem_read_o     = accept && read_raw;
  assign mem_write_o    = accept && write_raw;
  assign mem_wstrb_o    = mem_write_o ? strobes : 4'b0000;

  // trace
  assign commit_valid_o   = accept;
  assign commit_pc_o      = pc;
  assign commit_insn_o    = imem_rdata_i;
  assign commit_rd_we_o   = rf_we && (rd != 5'd0);
  assign commit_rd_addr_o = rd;
  assign commit_rd_data_o = rf_wdata;
endmodule
