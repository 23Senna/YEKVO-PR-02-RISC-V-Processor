// EduRV-32 integrated five-stage core (HDS-PI). This file only connects: every function is in a named block, every state is in u_pc, u_if_id, u_id_ex, u_ex_mem, u_mem_wb and u_regfile.
// Connection numbers C01 to C42: CH17/docs/connection_matrix.csv. Instruction and data memory answer in the same cycle.
module edurv32_core (
  input  logic        clk_i,
  input  logic        rst_ni,
  output logic [31:0] imem_addr_o,
  input  logic [31:0] imem_rdata_i,
  output logic        dmem_req_o,
  output logic        dmem_we_o,
  output logic [31:0] dmem_addr_o,
  output logic [31:0] dmem_wdata_o,
  output logic [3:0]  dmem_be_o,
  input  logic [31:0] dmem_rdata_i,
  output logic        commit_valid_o,       // commit_*: observation only
  output logic [4:0]  commit_status_o,      // supported, deferred, illegal, access misaligned, target misaligned
  output logic [31:0] commit_pc_o,
  output logic [31:0] commit_insn_o,
  output logic [31:0] commit_next_pc_o,
  output logic        commit_rd_we_o,
  output logic [4:0]  commit_rd_addr_o,
  output logic [31:0] commit_rd_data_o,
  output logic        commit_store_o,
  output logic [31:0] commit_mem_addr_o,
  output logic [31:0] commit_mem_wdata_o,
  output logic [3:0]  commit_mem_be_o
);
  edurv32_pipe_pkg::if_id_t  if_id_d, if_id_q;
  edurv32_pipe_pkg::id_ex_t  id_ex_d, id_ex_q;
  edurv32_pipe_pkg::ex_mem_t ex_mem_d, ex_mem_q;
  edurv32_pipe_pkg::mem_wb_t mem_wb_d, mem_wb_q;
  logic        if_id_valid, id_ex_valid, ex_mem_valid, mem_wb_valid, if_id_en, if_id_valid_d, id_ex_valid_d, ex_mem_valid_d;
  logic [31:0] pc, next_pc, rf_rs1, rf_rs2, id_rs1, id_rs2, rf_wdata, target, redirect_target;
  logic [4:0]  rs1, rs2, ex_rs1, ex_rs2, rf_waddr;
  logic        use_rs1, use_rs2, ex_use_rs1, ex_use_rs2, wb_to_rs1, wb_to_rs2, rf_we, taken, permitted, mem_accept, wb_permitted, stall, redirect, stop, kill_if, kill_id, kill_ex;
  logic [1:0]  fwd_a, fwd_b;
  /* verilator lint_off UNUSEDSIGNAL */
  logic [31:0] ex_rs1_value, ex_rs2_value, redirect_pc;                     // observation
  /* verilator lint_on UNUSEDSIGNAL */

  // Fetch
  edurv32_pc u_pc (.clk_i(clk_i), .rst_ni(rst_ni), .next_pc_i(next_pc), .pc_o(pc));
  assign imem_addr_o   = pc;
  assign if_id_d.pc    = pc;
  assign if_id_d.instr = imem_rdata_i;

  // State arbiter: reset (in the registers), stop, redirect, stall, advance
  edurv32_flow_next u_state_next (
    .pc_i(pc), .fetch_valid_i(1'b1), .if_id_valid_i(if_id_valid), .id_ex_valid_i(id_ex_valid), .stall_i(stall), .redirect_i(redirect), .target_i(redirect_target), .stop_i(stop), .stop_pc_i(ex_mem_q.pc),
    .kill_if_i(kill_if), .kill_id_i(kill_id), .kill_ex_i(kill_ex), .next_pc_o(next_pc), .if_id_en_o(if_id_en), .if_id_valid_o(if_id_valid_d), .id_ex_valid_o(id_ex_valid_d), .ex_mem_valid_o(ex_mem_valid_d)
  );
  edurv32_pipe_reg #(.W($bits(if_id_d))) u_if_id (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(if_id_en), .valid_i(if_id_valid_d), .payload_i(if_id_d), .valid_o(if_id_valid), .payload_o(if_id_q));

  // Decode and register read
  edurv32_regfile u_regfile (.clk_i(clk_i), .raddr1_i(rs1), .raddr2_i(rs2), .rdata1_o(rf_rs1), .rdata2_o(rf_rs2), .we_i(rf_we), .waddr_i(rf_waddr), .wdata_i(rf_wdata));
  edurv32_operand_mux u_id_rs1 (.sel_i({1'b0, wb_to_rs1}), .id_ex_i(rf_rs1), .mem_wb_i(mem_wb_q.data), .ex_mem_i(32'd0), .value_o(id_rs1));
  edurv32_operand_mux u_id_rs2 (.sel_i({1'b0, wb_to_rs2}), .id_ex_i(rf_rs2), .mem_wb_i(mem_wb_q.data), .ex_mem_i(32'd0), .value_o(id_rs2));
  edurv32_core_decode u_decode (.if_id_i(if_id_q), .rs1_value_i(id_rs1), .rs2_value_i(id_rs2), .rs1_o(rs1), .rs2_o(rs2), .use_rs1_o(use_rs1), .use_rs2_o(use_rs2), .id_ex_o(id_ex_d));
  edurv32_pipe_reg #(.W($bits(id_ex_d) + 12)) u_id_ex (
    .clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(id_ex_valid_d), .payload_i({use_rs1, use_rs2, rs1, rs2, id_ex_d}),
    .valid_o(id_ex_valid), .payload_o({ex_use_rs1, ex_use_rs2, ex_rs1, ex_rs2, id_ex_q})
  );

  // Data hazards
  edurv32_core_hazard u_hazard (
    .id_valid_i(if_id_valid), .id_use_rs1_i(use_rs1), .id_use_rs2_i(use_rs2), .id_rs1_i(rs1), .id_rs2_i(rs2),
    .ex_valid_i(id_ex_valid), .ex_load_i(id_ex_q.is_load), .ex_mem_supported_i(id_ex_q.mem_supported), .ex_rd_i(id_ex_q.rd), .ex_use_rs1_i(ex_use_rs1), .ex_use_rs2_i(ex_use_rs2), .ex_rs1_i(ex_rs1), .ex_rs2_i(ex_rs2),
    .mem_valid_i(ex_mem_valid), .mem_permitted_i(mem_accept), .mem_rf_write_i(ex_mem_q.rf_write), .mem_load_i(ex_mem_q.is_load), .mem_rd_i(ex_mem_q.rd),
    .wb_valid_i(mem_wb_valid), .wb_permitted_i(wb_permitted), .wb_write_i(mem_wb_q.rf_write), .wb_rd_i(mem_wb_q.rd),
    .stall_o(stall), .fwd_a_o(fwd_a), .fwd_b_o(fwd_b), .wb_to_rs1_o(wb_to_rs1), .wb_to_rs2_o(wb_to_rs2)
  );

  // Execute
  edurv32_core_execute u_execute (
    .id_ex_i(id_ex_q), .fwd_a_i(fwd_a), .fwd_b_i(fwd_b), .mem_value_i(ex_mem_q.result), .wb_value_i(mem_wb_q.data),
    .rs1_value_o(ex_rs1_value), .rs2_value_o(ex_rs2_value), .taken_o(taken), .permitted_o(permitted), .target_o(target), .ex_mem_o(ex_mem_d)
  );
  edurv32_pipe_reg #(.W($bits(ex_mem_d))) u_ex_mem (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(ex_mem_valid_d), .payload_i(ex_mem_d), .valid_o(ex_mem_valid), .payload_o(ex_mem_q));

  // Control hazards
  edurv32_core_redirect u_redirect (
    .ex_valid_i(id_ex_valid), .ex_permitted_i(permitted), .ex_taken_i(taken), .ex_pc_i(id_ex_q.pc), .ex_target_i(target), .mem_valid_i(ex_mem_valid), .mem_accept_i(mem_accept),
    .redirect_o(redirect), .owner_pc_o(redirect_pc), .target_o(redirect_target), .stop_o(stop), .kill_if_o(kill_if), .kill_id_o(kill_id), .kill_ex_o(kill_ex)
  );

  // Memory
  edurv32_core_memory u_memory (
    .valid_i(ex_mem_valid), .ex_mem_i(ex_mem_q), .dmem_rdata_i(dmem_rdata_i), .dmem_req_o(dmem_req_o), .dmem_we_o(dmem_we_o), .dmem_addr_o(dmem_addr_o), .dmem_wdata_o(dmem_wdata_o), .dmem_be_o(dmem_be_o),
    .accept_o(mem_accept), .mem_wb_o(mem_wb_d)
  );
  edurv32_pipe_reg #(.W($bits(mem_wb_d))) u_mem_wb (.clk_i(clk_i), .rst_ni(rst_ni), .en_i(1'b1), .valid_i(ex_mem_valid), .payload_i(mem_wb_d), .valid_o(mem_wb_valid), .payload_o(mem_wb_q));

  // Commit
  edurv32_core_commit u_commit (
    .valid_i(mem_wb_valid), .status_i({mem_wb_q.supported, mem_wb_q.deferred, mem_wb_q.illegal, mem_wb_q.access_misaligned, mem_wb_q.target_misaligned}),
    .rf_write_i(mem_wb_q.rf_write), .store_i(mem_wb_q.store), .rd_i(mem_wb_q.rd), .data_i(mem_wb_q.data), .permitted_o(wb_permitted), .rf_we_o(rf_we), .rf_waddr_o(rf_waddr), .rf_wdata_o(rf_wdata), .store_o(commit_store_o), .status_o(commit_status_o)
  );
  assign commit_valid_o     = wb_permitted;
  assign commit_pc_o        = mem_wb_q.pc;
  assign commit_insn_o      = mem_wb_q.instr;
  assign commit_next_pc_o   = mem_wb_q.next_pc;
  assign commit_rd_we_o     = rf_we;
  assign commit_rd_addr_o   = rf_waddr;
  assign commit_rd_data_o   = rf_wdata;
  assign commit_mem_addr_o  = mem_wb_q.store_addr;
  assign commit_mem_wdata_o = mem_wb_q.store_data;
  assign commit_mem_be_o    = mem_wb_q.store_strobe;
endmodule
