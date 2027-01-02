// Five-stage EduRV-32 with forwarding and load-use stall (HDS-DH). It is the Chapter 14 core plus the blocks of Chapter 15.
// No flush: after a taken branch, a jump or an unhandled instruction the next instruction must come 5 slots later (Chapter 16).
// fetch_valid_i = 0 puts an empty slot into the pipeline. While stall_o = 1 the fetch input is not taken and must stay the same.
module edurv32_hazard_core (
  input  logic        clk_i,
  input  logic        rst_ni,
  input  logic        fetch_valid_i,
  output logic [31:0] imem_addr_o,
  input  logic [31:0] imem_rdata_i,
  output logic [31:0] dmem_raddr_o,
  output logic        dmem_read_o,
  input  logic [31:0] dmem_rdata_i,
  output logic [31:0] dmem_waddr_o,
  output logic        dmem_write_o,
  output logic [31:0] dmem_wdata_o,
  output logic [3:0]  dmem_wstrb_o,
  output logic        supported_o,
  output logic        deferred_o,
  output logic        illegal_o,
  output logic        access_misaligned_o,
  output logic        target_misaligned_o,
  output logic        commit_valid_o,
  output logic [31:0] commit_pc_o,
  output logic [31:0] commit_insn_o,
  output logic [31:0] commit_next_pc_o,
  output logic        commit_rd_we_o,
  output logic [4:0]  commit_rd_addr_o,
  output logic [31:0] commit_rd_data_o,
  output logic [4:0]  stage_valid_o,      // IF, ID, EX, MEM, WB
  output logic        stall_o,
  output logic [1:0]  fwd_a_o,            // source of operand rs1 in EX: 00 ID/EX, 01 MEM/WB, 10 EX/MEM
  output logic [1:0]  fwd_b_o,            // source of operand rs2 in EX
  output logic        store_fwd_o         // the load in MEM takes bytes from the store in WB
);
  edurv32_pipe_pkg::if_id_t  if_id_d, if_id_q;
  edurv32_pipe_pkg::id_ex_t  id_ex_d, id_ex_q;
  edurv32_pipe_pkg::ex_mem_t ex_mem_d, ex_mem_q;
  edurv32_pipe_pkg::mem_wb_t mem_wb_d, mem_wb_q;
  logic        if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid, redirect;
  logic [31:0] pc, imm, rs1_data, rs2_data, alu_a, alu_b, alu_result, wb_value, flow_next_pc, load_data, final_data, store_word;
  logic [6:0]  opcode, funct7;
  logic [4:0]  rs1, rs2;
  logic [3:0]  dec_op, strobes;
  logic [2:0]  imm_kind;
  logic        dec_valid, dec_illegal, imm_illegal, route_illegal, alu_illegal, flow_illegal, read_raw, write_raw, access_misaligned_raw, raw_supported, accept, rf_write, commit_ok, rf_we;
  logic        use_rs1, use_rs2, ex_use_rs1, ex_use_rs2, pc_en, if_id_en, id_ex_valid_d, wb_to_rs1, wb_to_rs2;
  logic [4:0]  ex_rs1, ex_rs2;
  logic [31:0] ex_rs1_value, ex_rs2_value, load_word;
  logic        st_supported, st_deferred, st_illegal, st_access, st_target;

  // IF. The PC goes to the next word after each fetch. Any other next PC is written when its instruction commits.
  assign imem_addr_o = pc;
  assign if_id_d.pc    = pc;
  assign if_id_d.instr = imem_rdata_i;
  edurv32_pc u_pc (.clk_i(clk_i), .rst_ni(rst_ni), .next_pc_i(redirect ? mem_wb_q.next_pc : (fetch_valid_i && pc_en) ? pc + 32'd4 : pc), .pc_o(pc));
  edurv32_pipe_reg #(.W($bits(if_id_d))) u_if_id (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(if_id_en), .valid_i(fetch_valid_i), .payload_i(if_id_d), .valid_o(if_id_valid), .payload_o(if_id_q));
  edurv32_pipe_reg #(.W($bits(id_ex_d) + 12)) u_id_ex (
    .clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(id_ex_valid_d), .payload_i({use_rs1, use_rs2, rs1, rs2, id_ex_d}),
    .valid_o(id_ex_valid), .payload_o({ex_use_rs1, ex_use_rs2, ex_rs1, ex_rs2, id_ex_q})
  );

  /* verilator lint_off PINCONNECTEMPTY */
  // ID
  assign id_ex_d.pc               = if_id_q.pc;
  assign id_ex_d.instr            = if_id_q.instr;
  assign id_ex_d.rs1_value        = wb_to_rs1 ? mem_wb_q.data : rs1_data;   // the register file still gives the old value in this cycle
  assign id_ex_d.rs2_value        = wb_to_rs2 ? mem_wb_q.data : rs2_data;
  assign id_ex_d.imm              = imm;
  assign id_ex_d.internal_illegal = imm_illegal;
  edurv32_instruction_fields u_fields (.instruction_i(if_id_q.instr), .opcode_o(opcode), .rd_o(id_ex_d.rd), .funct3_o(id_ex_d.funct3), .rs1_o(rs1), .rs2_o(rs2), .funct7_o(funct7));
  edurv32_alu_decode u_alu_decode (.opcode_i(opcode), .funct3_i(id_ex_d.funct3), .funct7_i(funct7), .alu_operation_o(dec_op), .operand_b_is_imm_o(), .valid_o(dec_valid), .illegal_o(dec_illegal));
  edurv32_control_unit u_control (
    .opcode_i(opcode), .funct3_i(id_ex_d.funct3), .alu_dec_operation_i(dec_op), .alu_dec_valid_i(dec_valid), .alu_dec_illegal_i(dec_illegal),
    .imm_kind_o(imm_kind), .alu_operation_o(id_ex_d.alu_op), .alu_a_sel_o(id_ex_d.a_sel), .alu_b_sel_o(id_ex_d.b_sel), .wb_sel_o(id_ex_d.wb_sel), .rf_we_o(id_ex_d.rf_write),
    .is_branch_o(id_ex_d.is_branch), .is_jal_o(id_ex_d.is_jal), .is_jalr_o(id_ex_d.is_jalr), .supported_o(id_ex_d.base_supported), .deferred_o(id_ex_d.base_deferred), .illegal_o(id_ex_d.base_illegal)
  );
  edurv32_imm_gen u_imm (.instruction_i(if_id_q.instr), .imm_kind_i(imm_kind), .imm_o(imm), .illegal_kind_o(imm_illegal));
  edurv32_mem_decode u_mem_decode (.opcode_i(opcode), .funct3_i(id_ex_d.funct3), .is_load_o(id_ex_d.is_load), .is_store_o(id_ex_d.is_store), .size_o(id_ex_d.mem_size), .load_unsigned_o(id_ex_d.load_unsigned), .supported_o(id_ex_d.mem_supported), .illegal_o(id_ex_d.mem_illegal));
  edurv32_regfile u_regfile (.clk_i(clk_i), .raddr1_i(rs1), .raddr2_i(rs2), .rdata1_o(rs1_data), .rdata2_o(rs2_data), .we_i(rf_we), .waddr_i(mem_wb_q.rd), .wdata_i(mem_wb_q.data));

  edurv32_source_use u_source_use (.opcode_i(opcode), .supported_i(id_ex_d.base_supported || id_ex_d.mem_supported), .use_rs1_o(use_rs1), .use_rs2_o(use_rs2));
  edurv32_hazard_compare u_wb_rs1 (.use_i(use_rs1), .rs_i(rs1), .valid_i(mem_wb_valid), .permitted_i(commit_ok), .write_i(mem_wb_q.rf_write), .rd_i(mem_wb_q.rd), .match_o(wb_to_rs1));
  edurv32_hazard_compare u_wb_rs2 (.use_i(use_rs2), .rs_i(rs2), .valid_i(mem_wb_valid), .permitted_i(commit_ok), .write_i(mem_wb_q.rf_write), .rd_i(mem_wb_q.rd), .match_o(wb_to_rs2));
  edurv32_stall_control u_stall (
    .if_id_valid_i(if_id_valid), .use_rs1_i(use_rs1), .use_rs2_i(use_rs2), .rs1_i(rs1), .rs2_i(rs2), .id_ex_valid_i(id_ex_valid), .id_ex_load_i(id_ex_q.is_load && id_ex_q.mem_supported), .id_ex_rd_i(id_ex_q.rd),
    .stall_o(stall_o), .pc_en_o(pc_en), .if_id_en_o(if_id_en), .id_ex_valid_o(id_ex_valid_d)
  );

  // EX. Both operands first pass the forwarding muxes.
  edurv32_forward_select u_forward (
    .use_rs1_i(ex_use_rs1), .use_rs2_i(ex_use_rs2), .rs1_i(ex_rs1), .rs2_i(ex_rs2),
    .ex_mem_valid_i(ex_mem_valid), .ex_mem_permitted_i(accept), .ex_mem_write_i(ex_mem_q.rf_write || ex_mem_q.is_load), .ex_mem_ready_i(!ex_mem_q.is_load), .ex_mem_rd_i(ex_mem_q.rd),
    .mem_wb_valid_i(mem_wb_valid), .mem_wb_permitted_i(commit_ok), .mem_wb_write_i(mem_wb_q.rf_write), .mem_wb_rd_i(mem_wb_q.rd), .sel_a_o(fwd_a_o), .sel_b_o(fwd_b_o)
  );
  edurv32_operand_mux u_operand_a (.sel_i(fwd_a_o), .id_ex_i(id_ex_q.rs1_value), .mem_wb_i(mem_wb_q.data), .ex_mem_i(ex_mem_q.result), .value_o(ex_rs1_value));
  edurv32_operand_mux u_operand_b (.sel_i(fwd_b_o), .id_ex_i(id_ex_q.rs2_value), .mem_wb_i(mem_wb_q.data), .ex_mem_i(ex_mem_q.result), .value_o(ex_rs2_value));
  edurv32_datapath_select u_select (
    .rs1_data_i(ex_rs1_value), .rs2_data_i(ex_rs2_value), .pc_i(id_ex_q.pc), .imm_i(id_ex_q.imm), .alu_result_i(alu_result),
    .alu_a_sel_i(id_ex_q.a_sel), .alu_b_sel_i(id_ex_q.b_sel || id_ex_q.mem_supported), .wb_sel_i(id_ex_q.wb_sel), .alu_a_o(alu_a), .alu_b_o(alu_b), .wb_data_o(wb_value), .illegal_o(route_illegal)
  );
  edurv32_alu u_alu (.a_i(alu_a), .b_i(alu_b), .operation_i(id_ex_q.alu_op), .result_o(alu_result), .zero_o(), .negative_o(), .carry_o(), .overflow_o(), .illegal_o(alu_illegal));
  edurv32_control_flow u_flow (
    .pc_i(id_ex_q.pc), .rs1_i(ex_rs1_value), .rs2_i(ex_rs2_value), .imm_i(id_ex_q.imm), .funct3_i(id_ex_q.funct3), .is_branch_i(id_ex_q.is_branch), .is_jal_i(id_ex_q.is_jal), .is_jalr_i(id_ex_q.is_jalr),
    .next_pc_o(flow_next_pc), .link_o(), .branch_taken_o(), .redirect_o(), .target_misaligned_o(ex_mem_d.target_misaligned), .illegal_o(flow_illegal)
  );
  assign ex_mem_d.pc               = id_ex_q.pc;
  assign ex_mem_d.instr            = id_ex_q.instr;
  assign ex_mem_d.result           = id_ex_q.mem_supported ? alu_result : wb_value;
  assign ex_mem_d.store_data       = ex_rs2_value;
  assign ex_mem_d.next_pc          = flow_next_pc;
  assign ex_mem_d.rd               = id_ex_q.rd;
  assign ex_mem_d.rf_write         = id_ex_q.rf_write;
  assign ex_mem_d.is_load          = id_ex_q.is_load;
  assign ex_mem_d.is_store         = id_ex_q.is_store;
  assign ex_mem_d.mem_size         = id_ex_q.mem_size;
  assign ex_mem_d.load_unsigned    = id_ex_q.load_unsigned;
  assign ex_mem_d.base_supported   = id_ex_q.base_supported;
  assign ex_mem_d.base_deferred    = id_ex_q.base_deferred;
  assign ex_mem_d.base_illegal     = id_ex_q.base_illegal;
  assign ex_mem_d.mem_supported    = id_ex_q.mem_supported;
  assign ex_mem_d.mem_illegal      = id_ex_q.mem_illegal;
  assign ex_mem_d.internal_illegal = id_ex_q.internal_illegal || route_illegal || alu_illegal || flow_illegal;
  edurv32_pipe_back u_back (
    .clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .id_ex_valid_i(id_ex_valid), .ex_mem_i(ex_mem_d), .ex_mem_valid_o(ex_mem_valid), .ex_mem_o(ex_mem_q),
    .mem_wb_i(mem_wb_d), .mem_wb_valid_o(mem_wb_valid), .mem_wb_o(mem_wb_q)
  );

  // MEM. A load reads here. A store is only prepared; it is released in WB.
  edurv32_mem_path u_mem_path (
    .is_load_i(ex_mem_q.is_load), .is_store_i(ex_mem_q.is_store), .supported_i(ex_mem_q.mem_supported), .size_i(ex_mem_q.mem_size), .effective_addr_i(ex_mem_q.result),
    .mem_addr_o(dmem_raddr_o), .mem_read_o(read_raw), .mem_write_o(write_raw), .access_misaligned_o(access_misaligned_raw)
  );
  edurv32_store_unit u_store (.rs2_data_i(ex_mem_q.store_data), .byte_offset_i(ex_mem_q.result[1:0]), .size_i(ex_mem_q.mem_size), .mem_wdata_o(store_word), .mem_wstrb_o(strobes));
  edurv32_store_forward u_store_forward (.read_i(dmem_read_o), .raddr_i(dmem_raddr_o[31:2]), .rdata_i(dmem_rdata_i), .write_i(dmem_write_o), .waddr_i(dmem_waddr_o[31:2]), .wdata_i(dmem_wdata_o), .wstrb_i(dmem_wstrb_o), .hit_o(store_fwd_o), .rdata_o(load_word));
  edurv32_load_unit u_load (.mem_rdata_i(load_word), .byte_offset_i(ex_mem_q.result[1:0]), .size_i(ex_mem_q.mem_size), .unsigned_i(ex_mem_q.load_unsigned), .load_data_o(load_data));
  edurv32_status_compose u_status (
    .ch9_supported_i(ex_mem_q.base_supported), .ch9_deferred_i(ex_mem_q.base_deferred), .ch9_illegal_i(ex_mem_q.base_illegal), .is_memory_i(ex_mem_q.is_load || ex_mem_q.is_store), .mem_supported_i(ex_mem_q.mem_supported), .mem_illegal_i(ex_mem_q.mem_illegal),
    .access_misaligned_i(access_misaligned_raw), .target_misaligned_i(ex_mem_q.target_misaligned), .internal_illegal_i(ex_mem_q.internal_illegal),
    .raw_supported_o(raw_supported), .supported_o(st_supported), .deferred_o(st_deferred), .illegal_o(st_illegal), .access_misaligned_o(st_access), .target_misaligned_o(st_target)
  );
  edurv32_commit_compose u_commit (
    .raw_supported_i(raw_supported), .deferred_i(st_deferred), .illegal_i(st_illegal), .access_misaligned_i(st_access), .target_misaligned_i(st_target),
    .legacy_rf_we_i(ex_mem_q.rf_write), .legacy_wb_i(ex_mem_q.result), .load_i(ex_mem_q.is_load), .load_data_i(load_data), .accept_o(accept), .rf_we_o(rf_write), .rf_wdata_o(final_data)
  );
  /* verilator lint_on PINCONNECTEMPTY */
  assign dmem_read_o                = ex_mem_valid && accept && read_raw;
  assign mem_wb_d.pc                = ex_mem_q.pc;
  assign mem_wb_d.instr             = ex_mem_q.instr;
  assign mem_wb_d.data              = final_data;
  assign mem_wb_d.next_pc           = accept ? ex_mem_q.next_pc : ex_mem_q.pc;   // an unhandled instruction does not advance
  assign mem_wb_d.rd                = ex_mem_q.rd;
  assign mem_wb_d.rf_write          = rf_write;
  assign mem_wb_d.store             = write_raw;
  assign mem_wb_d.store_addr        = dmem_raddr_o;
  assign mem_wb_d.store_data        = store_word;
  assign mem_wb_d.store_strobe      = strobes;
  assign mem_wb_d.supported         = st_supported;
  assign mem_wb_d.deferred          = st_deferred;
  assign mem_wb_d.illegal           = st_illegal;
  assign mem_wb_d.access_misaligned = st_access;
  assign mem_wb_d.target_misaligned = st_target;

  // WB/COMMIT
  edurv32_pipe_commit_gate u_gate (
    .valid_i(mem_wb_valid), .illegal_i(mem_wb_q.illegal), .deferred_i(mem_wb_q.deferred), .access_misaligned_i(mem_wb_q.access_misaligned), .target_misaligned_i(mem_wb_q.target_misaligned),
    .rf_write_i(mem_wb_q.rf_write), .rd_i(mem_wb_q.rd), .store_i(mem_wb_q.store), .commit_ok_o(commit_ok), .rf_we_o(rf_we), .mem_we_o(dmem_write_o)
  );
  assign redirect     = mem_wb_valid && (mem_wb_q.next_pc != mem_wb_q.pc + 32'd4);
  assign dmem_waddr_o = mem_wb_q.store_addr;
  assign dmem_wdata_o = mem_wb_q.store_data;
  assign dmem_wstrb_o = dmem_write_o ? mem_wb_q.store_strobe : 4'b0000;

  // commit record and stage occupancy
  assign {supported_o, deferred_o, illegal_o, access_misaligned_o, target_misaligned_o} = mem_wb_valid ? {mem_wb_q.supported, mem_wb_q.deferred, mem_wb_q.illegal, mem_wb_q.access_misaligned, mem_wb_q.target_misaligned} : 5'b00000;
  assign commit_valid_o   = commit_ok;
  assign commit_pc_o      = mem_wb_q.pc;
  assign commit_insn_o    = mem_wb_q.instr;
  assign commit_next_pc_o = mem_wb_q.next_pc;
  assign commit_rd_we_o   = rf_we;
  assign commit_rd_addr_o = mem_wb_q.rd;
  assign commit_rd_data_o = mem_wb_q.data;
  assign stage_valid_o    = {fetch_valid_i, if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid};
endmodule
