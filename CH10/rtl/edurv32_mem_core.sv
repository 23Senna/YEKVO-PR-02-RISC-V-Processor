// Chapters 4 to 9 blocks, all unchanged, plus the Chapter 10 memory extension.
module edurv32_mem_core (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic        run_i,
  input  logic [31:0] instruction_i,
  input  logic [31:0] mem_rdata_i,
  output logic [31:0] mem_addr_o,
  output logic        mem_read_o,
  output logic        mem_write_o,
  output logic [31:0] mem_wdata_o,
  output logic [3:0]  mem_wstrb_o,
  output logic [31:0] pc_o,
  output logic [31:0] imm_o,
  output logic [31:0] rs1_data_o,
  output logic [31:0] rs2_data_o,
  output logic [31:0] alu_result_o,
  output logic [31:0] load_data_o,
  output logic [31:0] wb_data_o,
  output logic [31:0] next_pc_o,
  output logic        branch_taken_o,
  output logic        target_misaligned_o,
  output logic        access_misaligned_o,
  output logic        supported_o,
  output logic        deferred_o,
  output logic        illegal_o,
  output logic        load_commit_o,
  output logic        rf_commit_o
);
  logic [6:0]  opcode, funct7;
  logic [4:0]  rd, rs1, rs2;
  logic [2:0]  funct3, imm_kind;
  logic [3:0]  dec_operation, alu_operation, strobes;
  logic [1:0]  a_sel, wb_sel, size;
  logic        dec_valid, dec_illegal, b_sel, rf_we, is_branch, is_jal, is_jalr;
  logic        ch9_supported, ch9_deferred, ch9_illegal, is_load, is_store, load_unsigned, mem_supported, mem_illegal;
  logic        read_request, write_request, route_illegal, alu_illegal, flow_illegal, accept;
  logic [31:0] alu_a, alu_b, ch8_wb_data, accepted_pc;

  /* verilator lint_off PINCONNECTEMPTY */
  // decode and Chapter 9 control
  edurv32_instruction_fields u_fields (.instruction_i(instruction_i), .opcode_o(opcode), .rd_o(rd), .funct3_o(funct3), .rs1_o(rs1), .rs2_o(rs2), .funct7_o(funct7));
  edurv32_alu_decode u_decode (.opcode_i(opcode), .funct3_i(funct3), .funct7_i(funct7), .alu_operation_o(dec_operation), .operand_b_is_imm_o(), .valid_o(dec_valid), .illegal_o(dec_illegal));
  edurv32_control_unit u_control (
    .opcode_i(opcode), .funct3_i(funct3), .alu_dec_operation_i(dec_operation), .alu_dec_valid_i(dec_valid), .alu_dec_illegal_i(dec_illegal),
    .imm_kind_o(imm_kind), .alu_operation_o(alu_operation), .alu_a_sel_o(a_sel), .alu_b_sel_o(b_sel), .wb_sel_o(wb_sel), .rf_we_o(rf_we),
    .is_branch_o(is_branch), .is_jal_o(is_jal), .is_jalr_o(is_jalr), .supported_o(ch9_supported), .deferred_o(ch9_deferred), .illegal_o(ch9_illegal)
  );
  edurv32_imm_gen u_imm (.instruction_i(instruction_i), .imm_kind_i(imm_kind), .imm_o(imm_o), .illegal_kind_o());

  // registers, routes and ALU. For a load or store the ALU adds rs1 and the immediate.
  edurv32_regfile u_regfile (.clk_i(clk_i), .raddr1_i(rs1), .raddr2_i(rs2), .rdata1_o(rs1_data_o), .rdata2_o(rs2_data_o), .we_i(rf_commit_o), .waddr_i(rd), .wdata_i(wb_data_o));
  edurv32_datapath_select u_select (
    .rs1_data_i(rs1_data_o), .rs2_data_i(rs2_data_o), .pc_i(pc_o), .imm_i(imm_o), .alu_result_i(alu_result_o),
    .alu_a_sel_i(a_sel), .alu_b_sel_i(b_sel || mem_supported), .wb_sel_i(wb_sel), .alu_a_o(alu_a), .alu_b_o(alu_b), .wb_data_o(ch8_wb_data), .illegal_o(route_illegal)
  );
  edurv32_alu u_alu (.a_i(alu_a), .b_i(alu_b), .operation_i(alu_operation), .result_o(alu_result_o), .zero_o(), .negative_o(), .carry_o(), .overflow_o(), .illegal_o(alu_illegal));

  // memory extension
  edurv32_mem_decode u_mem_decode (.opcode_i(opcode), .funct3_i(funct3), .is_load_o(is_load), .is_store_o(is_store), .size_o(size), .load_unsigned_o(load_unsigned), .supported_o(mem_supported), .illegal_o(mem_illegal));
  edurv32_mem_path u_mem_path (
    .is_load_i(is_load), .is_store_i(is_store), .supported_i(mem_supported), .size_i(size), .effective_addr_i(alu_result_o),
    .mem_addr_o(mem_addr_o), .mem_read_o(read_request), .mem_write_o(write_request), .access_misaligned_o(access_misaligned_o)
  );
  edurv32_store_unit u_store (.rs2_data_i(rs2_data_o), .byte_offset_i(alu_result_o[1:0]), .size_i(size), .mem_wdata_o(mem_wdata_o), .mem_wstrb_o(strobes));
  edurv32_load_unit u_load (.mem_rdata_i(mem_rdata_i), .byte_offset_i(alu_result_o[1:0]), .size_i(size), .unsigned_i(load_unsigned), .load_data_o(load_data_o));
  edurv32_mem_compose u_compose (
    .ch9_supported_i(ch9_supported), .ch9_deferred_i(ch9_deferred), .ch9_illegal_i(ch9_illegal), .mem_supported_i(mem_supported), .mem_illegal_i(mem_illegal),
    .is_load_i(is_load), .access_misaligned_i(access_misaligned_o), .supported_o(supported_o), .deferred_o(deferred_o), .illegal_o(illegal_o), .load_commit_o(load_commit_o)
  );
  assign mem_read_o  = run_i && read_request;
  assign mem_write_o = run_i && write_request;
  assign mem_wstrb_o = mem_write_o ? strobes : 4'b0000;
  assign wb_data_o   = load_commit_o ? load_data_o : ch8_wb_data; // second selector, ADR-CH10-001

  // next address and commit
  edurv32_control_flow u_flow (
    .pc_i(pc_o), .rs1_i(rs1_data_o), .rs2_i(rs2_data_o), .imm_i(imm_o), .funct3_i(funct3), .is_branch_i(is_branch), .is_jal_i(is_jal), .is_jalr_i(is_jalr),
    .next_pc_o(next_pc_o), .link_o(), .branch_taken_o(branch_taken_o), .redirect_o(), .target_misaligned_o(target_misaligned_o), .illegal_o(flow_illegal)
  );
  /* verilator lint_on PINCONNECTEMPTY */
  assign accept      = run_i && supported_o && !target_misaligned_o && !route_illegal && !alu_illegal && !flow_illegal;
  assign rf_commit_o = accept && (rf_we || load_commit_o);
  assign accepted_pc = accept ? next_pc_o : pc_o;
  edurv32_pc u_pc (.clk_i(clk_i), .rst_ni(rst_ni), .next_pc_i(accepted_pc), .pc_o(pc_o));
endmodule
